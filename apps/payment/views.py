from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
from .models import Payment, PaymentPlan
from .serializers import PaymentSerializer, PaymentPlanSerializer
from apps.financial.models import Income


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['parent', 'child', 'status', 'payment_type', 'payment_method']
    ordering_fields = ['due_date', 'payment_date', 'amount']
    ordering = ['-due_date']
    
    def perform_create(self, serializer):
        """Override create to auto-generate income if payment is marked as paid"""
        payment = serializer.save()
        
        # Si le paiement est créé avec un statut 'paid' et un montant payé, créer un revenu
        if payment.status == 'paid' and payment.amount_paid > 0:
            self._create_income_from_payment(payment, payment.amount_paid)
    
    def perform_update(self, serializer):
        """Override update to auto-generate income when payment status changes to paid"""
        old_payment = self.get_object()
        old_amount_paid = old_payment.amount_paid
        
        payment = serializer.save()
        
        # Si le montant payé a augmenté, créer un revenu pour la différence
        if payment.amount_paid > old_amount_paid:
            amount_difference = payment.amount_paid - old_amount_paid
            self._create_income_from_payment(payment, amount_difference)
    
    def _create_income_from_payment(self, payment, amount):
        """Helper method to create an income record from a payment"""
        try:
            income_category = 'tuition' if payment.payment_type == 'tuition' else 'other'
            
            parent_name = f"{payment.parent.first_name} {payment.parent.last_name}" if payment.parent else 'Unknown'
            child_name = f" - {payment.child.first_name} {payment.child.last_name}" if payment.child else ""
            
            Income.objects.create(
                source=f"Paiement {payment.get_payment_type_display()} - {parent_name}{child_name}",
                amount=amount,
                date=payment.payment_date or timezone.now().date(),
                category=income_category,
                notes=f"Généré automatiquement depuis le paiement #{payment.id}",
                created_by=self.request.user if self.request.user.is_authenticated else None
            )
        except Exception as e:
            print(f"Erreur lors de la création automatique du revenu: {e}")
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending payments"""
        payments = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(payments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get all overdue payments"""
        today = timezone.now().date()
        payments = self.get_queryset().filter(
            Q(status='pending') | Q(status='partially_paid'),
            due_date__lt=today
        )
        serializer = self.get_serializer(payments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_parent(self, request):
        """Get payments by parent with summary"""
        parent_id = request.query_params.get('parent_id')
        
        if not parent_id:
            return Response(
                {'error': 'parent_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        payments = self.get_queryset().filter(parent_id=parent_id)
        
        summary = {
            'total_amount': payments.aggregate(Sum('amount'))['amount__sum'] or 0,
            'total_paid': payments.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0,
            'pending': payments.filter(status='pending').count(),
            'paid': payments.filter(status='paid').count(),
            'overdue': payments.filter(status='overdue').count(),
        }
        
        serializer = self.get_serializer(payments, many=True)
        
        return Response({
            'summary': summary,
            'payments': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get payment statistics"""
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        
        query = self.get_queryset()
        
        if month and year:
            try:
                month = int(month)
                year = int(year)
                query = query.filter(payment_date__month=month, payment_date__year=year)
            except ValueError:
                pass
        
        stats = {
            'total_amount': query.aggregate(Sum('amount'))['amount__sum'] or 0,
            'total_paid': query.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0,
            'total_pending': query.filter(status='pending').aggregate(Sum('amount'))['amount__sum'] or 0,
            'count_paid': query.filter(status='paid').count(),
            'count_pending': query.filter(status='pending').count(),
            'count_overdue': query.filter(status='overdue').count(),
            'count_partially_paid': query.filter(status='partially_paid').count(),
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['post'])
    def record_payment(self, request):
        """Record a payment for a specific payment record"""
        payment_id = request.data.get('payment_id')
        amount_paid = request.data.get('amount_paid')
        method = request.data.get('payment_method')
        
        if not payment_id or not amount_paid:
            return Response(
                {'error': 'payment_id and amount_paid are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            payment = Payment.objects.get(id=payment_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError:
            return Response(
                {'error': 'Invalid payment_id'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            amount_paid = Decimal(str(amount_paid))
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid amount_paid value'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        balance = payment.amount - payment.amount_paid
        
        if amount_paid <= 0:
            return Response(
                {'error': 'Amount must be greater than 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if amount_paid > balance:
            return Response(
                {'error': f'Amount paid exceeds balance. Balance: {balance}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        payment.amount_paid = payment.amount_paid + amount_paid
        if method:
            payment.payment_method = method
        
        if payment.amount_paid >= payment.amount:
            payment.status = 'paid'
            payment.payment_date = timezone.now().date()
        elif payment.amount_paid > 0:
            payment.status = 'partially_paid'
        
        payment.save()
        
        # Créer automatiquement un revenu (Income) pour ce paiement
        try:
            # Déterminer la catégorie de revenu selon le type de paiement
            income_category = 'tuition' if payment.payment_type == 'tuition' else 'other'
            
            # Construire la description du revenu
            parent_name = f"{payment.parent.first_name} {payment.parent.last_name}" if payment.parent else 'Unknown'
            child_name = f" - {payment.child.first_name} {payment.child.last_name}" if payment.child else ""
            
            Income.objects.create(
                source=f"Paiement {payment.get_payment_type_display()} - {parent_name}{child_name}",
                amount=amount_paid,
                date=timezone.now().date(),
                category=income_category,
                notes=f"Généré automatiquement depuis le paiement #{payment.id}",
                created_by=request.user if request.user.is_authenticated else None
            )
        except Exception as e:
            # En cas d'erreur, on continue quand même (le paiement est enregistré)
            print(f"Erreur lors de la création automatique du revenu: {e}")
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)


class PaymentPlanViewSet(viewsets.ModelViewSet):
    queryset = PaymentPlan.objects.all()
    serializer_class = PaymentPlanSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['parent', 'child', 'is_active', 'frequency']
    ordering_fields = ['start_date']
    ordering = ['-start_date']
    
    @action(detail=False, methods=['get'])
    def active_plans(self, request):
        """Get all active payment plans"""
        plans = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(plans, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_parent(self, request):
        """Get payment plans for a specific parent"""
        parent_id = request.query_params.get('parent_id')
        
        if not parent_id:
            return Response(
                {'error': 'parent_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        plans = self.get_queryset().filter(parent_id=parent_id)
        serializer = self.get_serializer(plans, many=True)
        return Response(serializer.data)
