from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Sum, Q
from .models import Expense, Income, Profit


@receiver(post_save, sender=Expense)
@receiver(post_delete, sender=Expense)
def update_profit_on_expense_change(sender, instance, **kwargs):
    """Update profit records when an expense is created, updated, or deleted"""
    update_profit_for_date(instance.date)


@receiver(post_save, sender=Income)
@receiver(post_delete, sender=Income)
def update_profit_on_income_change(sender, instance, **kwargs):
    """Update profit records when an income is created, updated, or deleted"""
    update_profit_for_date(instance.date)


def update_profit_for_date(date):
    """Update profit records for a specific date (monthly and yearly)"""
    year = date.year
    month = date.month
    
    # Update monthly profit
    period_month = f"{year}-{month:02d}"
    filters = Q(date__year=year, date__month=month)
    
    total_expenses = Expense.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
    total_income = Income.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
    
    Profit.objects.update_or_create(
        period=period_month,
        defaults={
            'total_income': total_income,
            'total_expenses': total_expenses,
            'expense_count': Expense.objects.filter(filters).count(),
            'income_count': Income.objects.filter(filters).count(),
        }
    )
    
    # Update yearly profit
    period_year = str(year)
    filters = Q(date__year=year)
    
    total_expenses = Expense.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
    total_income = Income.objects.filter(filters).aggregate(Sum('amount'))['amount__sum'] or 0
    
    Profit.objects.update_or_create(
        period=period_year,
        defaults={
            'total_income': total_income,
            'total_expenses': total_expenses,
            'expense_count': Expense.objects.filter(filters).count(),
            'income_count': Income.objects.filter(filters).count(),
        }
    )
