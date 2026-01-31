from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Q
from datetime import datetime, timedelta
from django.utils import timezone

from .models import Expense, Income, Profit
from .serializers import (
    ExpenseSerializer, IncomeSerializer, FinancialSummarySerializer,
    ProfitSerializer, FinancialOverviewSerializer
)


class ExpenseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing expenses.
    
    Features:
    - Filter by date range, month/year, category
    - Upload invoices
    - Secure file handling
    """
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'date']
    search_fields = ['name', 'notes']
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']

    def perform_create(self, serializer):
        """Set the current user as the creator"""
        serializer.save(created_by=self.request.user)

    def perform_update(self, serializer):
        """Update expense while preserving original creator"""
        serializer.save()

    @action(detail=False, methods=['get'])
    def by_month(self, request):
        """
        Filter expenses by month and year.
        
        Query params:
        - year: int (e.g., 2024)
        - month: int (1-12)
        """
        year = request.query_params.get('year')
        month = request.query_params.get('month')

        if not year or not month:
            return Response(
                {'error': 'year and month parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
            month = int(month)
            if month < 1 or month > 12:
                raise ValueError
        except ValueError:
            return Response(
                {'error': 'Invalid year or month format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        expenses = self.get_queryset().filter(
            date__year=year,
            date__month=month
        )
        serializer = self.get_serializer(expenses, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """
        Filter expenses by category.
        
        Query params:
        - category: str (supplies, salaries, food, etc.)
        """
        category = request.query_params.get('category')

        if not category:
            return Response(
                {'error': 'category parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        expenses = self.get_queryset().filter(category=category)
        serializer = self.get_serializer(expenses, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def date_range(self, request):
        """
        Filter expenses by date range.
        
        Query params:
        - start_date: YYYY-MM-DD
        - end_date: YYYY-MM-DD
        """
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if not start_date or not end_date:
            return Response(
                {'error': 'start_date and end_date parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )

        expenses = self.get_queryset().filter(date__range=[start, end])
        serializer = self.get_serializer(expenses, many=True)
        return Response(serializer.data)


class IncomeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing income.
    
    Features:
    - Filter by date range, month/year, category
    """
    queryset = Income.objects.all()
    serializer_class = IncomeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'date']
    search_fields = ['source', 'notes']
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']

    def perform_create(self, serializer):
        """Set the current user as the creator"""
        serializer.save(created_by=self.request.user)

    def perform_update(self, serializer):
        """Update income while preserving original creator"""
        serializer.save()

    @action(detail=False, methods=['get'])
    def by_month(self, request):
        """
        Filter income by month and year.
        
        Query params:
        - year: int (e.g., 2024)
        - month: int (1-12)
        """
        year = request.query_params.get('year')
        month = request.query_params.get('month')

        if not year or not month:
            return Response(
                {'error': 'year and month parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
            month = int(month)
            if month < 1 or month > 12:
                raise ValueError
        except ValueError:
            return Response(
                {'error': 'Invalid year or month format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        income = self.get_queryset().filter(
            date__year=year,
            date__month=month
        )
        serializer = self.get_serializer(income, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """
        Filter income by category.
        
        Query params:
        - category: str (tuition, grants, donations, etc.)
        """
        category = request.query_params.get('category')

        if not category:
            return Response(
                {'error': 'category parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        income = self.get_queryset().filter(category=category)
        serializer = self.get_serializer(income, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def date_range(self, request):
        """
        Filter income by date range.
        
        Query params:
        - start_date: YYYY-MM-DD
        - end_date: YYYY-MM-DD
        """
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if not start_date or not end_date:
            return Response(
                {'error': 'start_date and end_date parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )

        income = self.get_queryset().filter(date__range=[start, end])
        serializer = self.get_serializer(income, many=True)
        return Response(serializer.data)


class FinancialSummaryViewSet(viewsets.ViewSet):
    """
    ViewSet for financial summary and analytics.
    
    Provides:
    - Monthly/yearly profit summary
    - Expense breakdown by category
    - Income breakdown by category
    """
    permission_classes = [IsAuthenticatedOrReadOnly]

    @action(detail=False, methods=['get'])
    def overview(self, request):
        """
        Get overall financial overview with all-time totals.
        
        Returns total expenses, income, profit, and counts.
        """
        total_expenses = Expense.objects.aggregate(Sum('amount'))['amount__sum'] or 0
        total_income = Income.objects.aggregate(Sum('amount'))['amount__sum'] or 0
        total_profit = total_income - total_expenses
        
        overview = {
            'total_all_expenses': total_expenses,
            'total_all_income': total_income,
            'total_profit': total_profit,
            'total_expense_count': Expense.objects.count(),
            'total_income_count': Income.objects.count(),
        }
        
        serializer = FinancialOverviewSerializer(overview)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def monthly_summary(self, request):
        """
        Get financial summary for a specific month.
        
        Query params:
        - year: int (e.g., 2024)
        - month: int (1-12)
        """
        year = request.query_params.get('year')
        month = request.query_params.get('month')

        if not year or not month:
            return Response(
                {'error': 'year and month parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
            month = int(month)
            if month < 1 or month > 12:
                raise ValueError
        except ValueError:
            return Response(
                {'error': 'Invalid year or month format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        summary = self._calculate_summary(year=year, month=month)
        serializer = FinancialSummarySerializer(summary)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def yearly_summary(self, request):
        """
        Get financial summary for a specific year.
        
        Query params:
        - year: int (e.g., 2024)
        """
        year = request.query_params.get('year')

        if not year:
            return Response(
                {'error': 'year parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
        except ValueError:
            return Response(
                {'error': 'Invalid year format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        summary = self._calculate_summary(year=year)
        serializer = FinancialSummarySerializer(summary)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def date_range_summary(self, request):
        """
        Get financial summary for a date range.
        
        Query params:
        - start_date: YYYY-MM-DD
        - end_date: YYYY-MM-DD
        """
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if not start_date or not end_date:
            return Response(
                {'error': 'start_date and end_date parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )

        summary = self._calculate_summary(start_date=start, end_date=end)
        serializer = FinancialSummarySerializer(summary)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def current_month(self, request):
        """Get financial summary for the current month"""
        today = timezone.now().date()
        summary = self._calculate_summary(year=today.year, month=today.month)
        serializer = FinancialSummarySerializer(summary)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def current_year(self, request):
        """Get financial summary for the current year"""
        today = timezone.now().date()
        summary = self._calculate_summary(year=today.year)
        serializer = FinancialSummarySerializer(summary)
        return Response(serializer.data)

    def _calculate_summary(self, year=None, month=None, start_date=None, end_date=None):
        """
        Calculate financial summary based on parameters.
        """
        # Build filter conditions
        filters_exp = Q()
        filters_inc = Q()

        if year and month:
            filters_exp = Q(date__year=year, date__month=month)
            filters_inc = Q(date__year=year, date__month=month)
            period = f"{year}-{month:02d}"
        elif year:
            filters_exp = Q(date__year=year)
            filters_inc = Q(date__year=year)
            period = str(year)
        elif start_date and end_date:
            filters_exp = Q(date__range=[start_date, end_date])
            filters_inc = Q(date__range=[start_date, end_date])
            period = f"{start_date} to {end_date}"
        else:
            period = "all"

        # Calculate totals
        expenses = Expense.objects.filter(filters_exp)
        income = Income.objects.filter(filters_inc)

        total_expenses = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
        total_income = income.aggregate(Sum('amount'))['amount__sum'] or 0
        profit = total_income - total_expenses

        # Calculate by category
        expenses_by_category = {}
        for exp in expenses.values('category').annotate(total=Sum('amount')):
            category_name = dict(Expense._meta.get_field('category').choices).get(exp['category'], exp['category'])
            expenses_by_category[category_name] = float(exp['total'])

        income_by_category = {}
        for inc in income.values('category').annotate(total=Sum('amount')):
            category_name = dict(Income._meta.get_field('category').choices).get(inc['category'], inc['category'])
            income_by_category[category_name] = float(inc['total'])

        return {
            'period': period,
            'total_expenses': total_expenses,
            'total_income': total_income,
            'profit': profit,
            'expense_count': expenses.count(),
            'income_count': income.count(),
            'expenses_by_category': expenses_by_category,
            'income_by_category': income_by_category,
        }


class ProfitViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing profit records.
    
    Profits are automatically calculated as Income - Expenses.
    """
    queryset = Profit.objects.all()
    serializer_class = ProfitSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['period']
    search_fields = ['period']
    ordering_fields = ['period', 'profit', 'created_at']
    ordering = ['-period']

    @action(detail=False, methods=['get'])
    def by_month(self, request):
        """
        Get profit records filtered by month/year.
        
        Query params:
        - year: int (e.g., 2024)
        - month: int (1-12)
        """
        year = request.query_params.get('year')
        month = request.query_params.get('month')

        if not year or not month:
            return Response(
                {'error': 'year and month parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
            month = int(month)
            if month < 1 or month > 12:
                raise ValueError
        except ValueError:
            return Response(
                {'error': 'Invalid year or month format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        period = f"{year}-{month:02d}"
        profits = self.get_queryset().filter(period=period)
        serializer = self.get_serializer(profits, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_year(self, request):
        """
        Get profit records filtered by year.
        
        Query params:
        - year: int (e.g., 2024)
        """
        year = request.query_params.get('year')

        if not year:
            return Response(
                {'error': 'year parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
        except ValueError:
            return Response(
                {'error': 'Invalid year format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        profits = self.get_queryset().filter(period=str(year))
        serializer = self.get_serializer(profits, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def calculate_and_save(self, request):
        """
        Calculate profits for a specific period and save to database.
        
        Request body:
        - year: int (required)
        - month: int (optional, 1-12)
        
        If month is provided, calculates monthly profit.
        If only year is provided, calculates yearly profit.
        """
        year = request.data.get('year')
        month = request.data.get('month')

        if not year:
            return Response(
                {'error': 'year is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            year = int(year)
            if month:
                month = int(month)
                if month < 1 or month > 12:
                    raise ValueError
        except ValueError:
            return Response(
                {'error': 'Invalid year or month format'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if month:
            period = f"{year}-{month:02d}"
            filters_exp = Q(date__year=year, date__month=month)
            filters_inc = Q(date__year=year, date__month=month)
        else:
            period = str(year)
            filters_exp = Q(date__year=year)
            filters_inc = Q(date__year=year)

        # Calculate totals
        expenses = Expense.objects.filter(filters_exp)
        income = Income.objects.filter(filters_inc)

        total_expenses = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
        total_income = income.aggregate(Sum('amount'))['amount__sum'] or 0

        # Create or update profit record
        profit_obj, created = Profit.objects.update_or_create(
            period=period,
            defaults={
                'total_income': total_income,
                'total_expenses': total_expenses,
                'expense_count': expenses.count(),
                'income_count': income.count(),
            }
        )

        serializer = self.get_serializer(profit_obj)
        return Response(
            {
                'message': 'Profit calculated and saved',
                'created': created,
                'profit': serializer.data
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )
