from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from .models import Expense, Income, ExpenseCategory, IncomeCategory

User = get_user_model()


class ExpenseModelTests(TestCase):
    """Test cases for the Expense model"""

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )

    def test_create_expense(self):
        """Test creating an expense"""
        expense = Expense.objects.create(
            name="Office supplies",
            amount=Decimal('150.50'),
            date=timezone.now().date(),
            category=ExpenseCategory.SUPPLIES,
            notes="Monthly purchase",
            created_by=self.admin_user
        )
        self.assertEqual(expense.name, "Office supplies")
        self.assertEqual(expense.amount, Decimal('150.50'))
        self.assertEqual(expense.category, ExpenseCategory.SUPPLIES)

    def test_expense_string_representation(self):
        """Test expense __str__ method"""
        expense = Expense.objects.create(
            name="Salaries",
            amount=Decimal('5000.00'),
            date=timezone.now().date(),
            category=ExpenseCategory.SALARIES,
            created_by=self.admin_user
        )
        self.assertIn('Salaries', str(expense))
        self.assertIn('5000', str(expense))

    def test_expense_ordering(self):
        """Test that expenses are ordered by date descending"""
        today = timezone.now().date()
        yesterday = today - timedelta(days=1)

        Expense.objects.create(
            name="Old expense",
            amount=Decimal('100.00'),
            date=yesterday,
            category=ExpenseCategory.SUPPLIES,
            created_by=self.admin_user
        )

        Expense.objects.create(
            name="Recent expense",
            amount=Decimal('200.00'),
            date=today,
            category=ExpenseCategory.SUPPLIES,
            created_by=self.admin_user
        )

        expenses = Expense.objects.all()
        self.assertEqual(expenses.first().name, "Recent expense")
        self.assertEqual(expenses.last().name, "Old expense")

    def test_expense_validation(self):
        """Test expense field validations"""
        # This would require serializer validation tests
        pass


class IncomeModelTests(TestCase):
    """Test cases for the Income model"""

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )

    def test_create_income(self):
        """Test creating an income entry"""
        income = Income.objects.create(
            source="Monthly tuition fees",
            amount=Decimal('10000.00'),
            date=timezone.now().date(),
            category=IncomeCategory.TUITION,
            notes="Collected from families",
            created_by=self.admin_user
        )
        self.assertEqual(income.source, "Monthly tuition fees")
        self.assertEqual(income.amount, Decimal('10000.00'))
        self.assertEqual(income.category, IncomeCategory.TUITION)

    def test_income_string_representation(self):
        """Test income __str__ method"""
        income = Income.objects.create(
            source="Donations",
            amount=Decimal('500.00'),
            date=timezone.now().date(),
            category=IncomeCategory.DONATIONS,
            created_by=self.admin_user
        )
        self.assertIn('Donations', str(income))
        self.assertIn('500', str(income))

    def test_income_ordering(self):
        """Test that income entries are ordered by date descending"""
        today = timezone.now().date()
        yesterday = today - timedelta(days=1)

        Income.objects.create(
            source="Old income",
            amount=Decimal('1000.00'),
            date=yesterday,
            category=IncomeCategory.TUITION,
            created_by=self.admin_user
        )

        Income.objects.create(
            source="Recent income",
            amount=Decimal('2000.00'),
            date=today,
            category=IncomeCategory.TUITION,
            created_by=self.admin_user
        )

        income_entries = Income.objects.all()
        self.assertEqual(income_entries.first().source, "Recent income")
        self.assertEqual(income_entries.last().source, "Old income")


class FinancialDataTests(TestCase):
    """Integration tests for financial data"""

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        self.today = timezone.now().date()

    def test_monthly_expense_aggregation(self):
        """Test aggregating expenses for a month"""
        # Create expenses for current month
        Expense.objects.create(
            name="Expense 1",
            amount=Decimal('100.00'),
            date=self.today,
            category=ExpenseCategory.SUPPLIES,
            created_by=self.admin_user
        )

        Expense.objects.create(
            name="Expense 2",
            amount=Decimal('200.00'),
            date=self.today,
            category=ExpenseCategory.FOOD,
            created_by=self.admin_user
        )

        from django.db.models import Sum
        total = Expense.objects.filter(
            date__year=self.today.year,
            date__month=self.today.month
        ).aggregate(Sum('amount'))['amount__sum']

        self.assertEqual(total, Decimal('300.00'))

    def test_profit_calculation(self):
        """Test profit calculation (income - expenses)"""
        Expense.objects.create(
            name="Operating expense",
            amount=Decimal('5000.00'),
            date=self.today,
            category=ExpenseCategory.SALARIES,
            created_by=self.admin_user
        )

        Income.objects.create(
            source="Tuition",
            amount=Decimal('8000.00'),
            date=self.today,
            category=IncomeCategory.TUITION,
            created_by=self.admin_user
        )

        from django.db.models import Sum
        total_expenses = Expense.objects.aggregate(Sum('amount'))['amount__sum'] or 0
        total_income = Income.objects.aggregate(Sum('amount'))['amount__sum'] or 0
        profit = total_income - total_expenses

        self.assertEqual(profit, Decimal('3000.00'))

    def test_category_breakdown(self):
        """Test breaking down expenses by category"""
        Expense.objects.create(
            name="Supplies",
            amount=Decimal('500.00'),
            date=self.today,
            category=ExpenseCategory.SUPPLIES,
            created_by=self.admin_user
        )

        Expense.objects.create(
            name="Food",
            amount=Decimal('1000.00'),
            date=self.today,
            category=ExpenseCategory.FOOD,
            created_by=self.admin_user
        )

        from django.db.models import Sum
        breakdown = {}
        for expense in Expense.objects.values('category').annotate(total=Sum('amount')):
            breakdown[expense['category']] = expense['total']

        self.assertEqual(len(breakdown), 2)
        self.assertEqual(breakdown[ExpenseCategory.SUPPLIES], Decimal('500.00'))
        self.assertEqual(breakdown[ExpenseCategory.FOOD], Decimal('1000.00'))
