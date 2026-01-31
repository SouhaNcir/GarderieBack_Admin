from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import datetime
from .models import Invoice, InvoiceItem
from .serializers import InvoiceSerializer, InvoiceItemSerializer


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['parent', 'child', 'status', 'issue_date']
    ordering_fields = ['issue_date', 'due_date', 'total']
    ordering = ['-issue_date']
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending invoices"""
        invoices = self.get_queryset().filter(status__in=['draft', 'sent'])
        serializer = self.get_serializer(invoices, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get all overdue invoices"""
        today = timezone.now().date()
        invoices = self.get_queryset().filter(
            Q(status__in=['draft', 'sent']),
            due_date__lt=today
        )
        serializer = self.get_serializer(invoices, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_parent(self, request):
        """Get invoices by parent with summary"""
        parent_id = request.query_params.get('parent_id')
        
        if not parent_id:
            return Response(
                {'error': 'parent_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        invoices = self.get_queryset().filter(parent_id=parent_id)
        
        summary = {
            'total_amount': invoices.aggregate(Sum('total'))['total__sum'] or 0,
            'total_paid': invoices.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0,
            'pending': invoices.filter(status__in=['draft', 'sent']).count(),
            'paid': invoices.filter(status='paid').count(),
            'overdue': invoices.filter(status='overdue').count(),
        }
        
        serializer = self.get_serializer(invoices, many=True)
        
        return Response({
            'summary': summary,
            'invoices': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get invoice statistics"""
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        
        query = self.get_queryset()
        
        if month and year:
            try:
                month = int(month)
                year = int(year)
                query = query.filter(issue_date__month=month, issue_date__year=year)
            except ValueError:
                pass
        
        stats = {
            'total_amount': query.aggregate(Sum('total'))['total__sum'] or 0,
            'total_paid': query.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0,
            'pending_amount': query.filter(status__in=['draft', 'sent']).aggregate(Sum('total'))['total__sum'] or 0,
            'count_draft': query.filter(status='draft').count(),
            'count_sent': query.filter(status='sent').count(),
            'count_paid': query.filter(status='paid').count(),
            'count_overdue': query.filter(status='overdue').count(),
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['post'])
    def record_payment(self, request):
        """Record a payment for an invoice"""
        invoice_id = request.data.get('invoice_id')
        amount_paid = request.data.get('amount_paid')
        
        if not invoice_id or not amount_paid:
            return Response(
                {'error': 'invoice_id and amount_paid are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            invoice = Invoice.objects.get(id=invoice_id)
        except Invoice.DoesNotExist:
            return Response(
                {'error': 'Invoice not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        amount_paid = float(amount_paid)
        
        if amount_paid > invoice.balance:
            return Response(
                {'error': f'Amount paid exceeds balance. Balance: {invoice.balance}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        invoice.paid_amount += amount_paid
        
        if invoice.paid_amount >= invoice.total:
            invoice.status = 'paid'
            invoice.payment_date = timezone.now().date()
        
        invoice.save()
        
        serializer = self.get_serializer(invoice)
        return Response(serializer.data)


class InvoiceItemViewSet(viewsets.ModelViewSet):
    queryset = InvoiceItem.objects.all()
    serializer_class = InvoiceItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['invoice']
    ordering = ['created_at']
    
    def perform_create(self, serializer):
        serializer.save()
        # Update invoice totals after adding item
        invoice = serializer.instance.invoice
        invoice.calculate_totals()
        invoice.save()
    
    def perform_update(self, serializer):
        serializer.save()
        # Update invoice totals after updating item
        invoice = serializer.instance.invoice
        invoice.calculate_totals()
        invoice.save()
    
    def perform_destroy(self, instance):
        invoice = instance.invoice
        instance.delete()
        # Update invoice totals after removing item
        invoice.calculate_totals()
        invoice.save()
