from django.core.management.base import BaseCommand
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import datetime
from apps.financial.models import Expense, Income, Profit


class Command(BaseCommand):
    help = 'Calculate and populate all profits for existing expenses and income'

    def add_arguments(self, parser):
        parser.add_argument(
            '--year',
            type=int,
            help='Calculate profits for a specific year (e.g., 2024)'
        )
        parser.add_argument(
            '--month',
            type=int,
            help='Calculate profits for a specific month (1-12). Requires --year'
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Calculate profits for all months with data'
        )

    def handle(self, *args, **options):
        year = options.get('year')
        month = options.get('month')
        all_data = options.get('all', False)

        if month and not year:
            self.stdout.write(
                self.style.ERROR('Error: --month requires --year')
            )
            return

        if year and month and month not in range(1, 13):
            self.stdout.write(
                self.style.ERROR('Error: Month must be between 1 and 12')
            )
            return

        if month and year:
            # Calculate profit for specific month
            self.calculate_monthly_profit(year, month)
        elif year:
            # Calculate profit for specific year
            self.calculate_yearly_profit(year)
        elif all_data:
            # Calculate all profits
            self.calculate_all_profits()
        else:
            # Default: calculate for current month and year
            today = timezone.now().date()
            self.calculate_monthly_profit(today.year, today.month)
            self.calculate_yearly_profit(today.year)

    def calculate_monthly_profit(self, year, month):
        """Calculate profit for a specific month"""
        period = f"{year}-{month:02d}"
        
        filters = Q(date__year=year, date__month=month)
        
        total_expenses = Expense.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
        total_income = Income.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
        
        profit_obj, created = Profit.objects.update_or_create(
            period=period,
            defaults={
                'total_income': total_income,
                'total_expenses': total_expenses,
                'expense_count': Expense.objects.filter(filters).count(),
                'income_count': Income.objects.filter(filters).count(),
            }
        )
        
        status = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(
                f'{status} profit for {period}: '
                f'Income: ${total_income}, Expenses: ${total_expenses}, '
                f'Profit: ${profit_obj.profit}'
            )
        )

    def calculate_yearly_profit(self, year):
        """Calculate profit for a specific year"""
        period = str(year)
        
        filters = Q(date__year=year)
        
        total_expenses = Expense.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
        total_income = Income.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
        
        profit_obj, created = Profit.objects.update_or_create(
            period=period,
            defaults={
                'total_income': total_income,
                'total_expenses': total_expenses,
                'expense_count': Expense.objects.filter(filters).count(),
                'income_count': Income.objects.filter(filters).count(),
            }
        )
        
        status = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(
                f'{status} profit for {period}: '
                f'Income: ${total_income}, Expenses: ${total_expenses}, '
                f'Profit: ${profit_obj.profit}'
            )
        )

    def calculate_all_profits(self):
        """Calculate profits for all months and years with data"""
        # Get all unique years and months from expenses and income
        expense_dates = Expense.objects.values_list('date__year', 'date__month').distinct()
        income_dates = Income.objects.values_list('date__year', 'date__month').distinct()
        
        # Combine and get unique combinations
        all_dates = set(expense_dates) | set(income_dates)
        
        if not all_dates:
            self.stdout.write(self.style.WARNING('No expenses or income data found'))
            return
        
        # Calculate monthly profits
        for year, month in sorted(all_dates):
            self.calculate_monthly_profit(year, month)
        
        # Calculate yearly profits
        years = set(year for year, month in all_dates)
        for year in sorted(years):
            self.calculate_yearly_profit(year)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully calculated profits for {len(all_dates)} month(s) '
                f'and {len(years)} year(s)'
            )
        )
