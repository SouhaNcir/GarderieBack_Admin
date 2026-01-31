from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.contrib.auth import get_user_model


class ExpenseCategory(models.TextChoices):
    SUPPLIES = 'supplies', 'Supplies'
    SALARIES = 'salaries', 'Salaries'
    FOOD = 'food', 'Food'
    MAINTENANCE = 'maintenance', 'Maintenance'
    UTILITIES = 'utilities', 'Utilities'
    RENT = 'rent', 'Rent'
    INSURANCE = 'insurance', 'Insurance'
    TRANSPORTATION = 'transportation', 'Transportation'
    EQUIPMENT = 'equipment', 'Equipment'
    TRAINING = 'training', 'Staff Training'
    OTHER = 'other', 'Other'


class IncomeCategory(models.TextChoices):
    TUITION = 'tuition', 'Tuition Fees'
    GRANTS = 'grants', 'Grants'
    DONATIONS = 'donations', 'Donations'
    SUBSIDIES = 'subsidies', 'Government Subsidies'
    OTHER = 'other', 'Other'


class Expense(models.Model):
    """Model for tracking daycare expenses"""
    name = models.CharField(max_length=255)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    date = models.DateField(default=timezone.now)
    category = models.CharField(
        max_length=50,
        choices=ExpenseCategory.choices,
        default=ExpenseCategory.OTHER
    )
    invoice = models.FileField(
        upload_to='invoices/',
        null=True,
        blank=True,
        help_text='Upload PDF or image of invoice'
    )
    other_category = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Specify category when "Other" is selected'
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        get_user_model(),
        on_delete=models.SET_NULL,
        null=True,
        related_name='expenses_created'
    )

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name_plural = 'Expenses'
        indexes = [
            models.Index(fields=['-date']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.name} - ${self.amount} ({self.date})"


class Income(models.Model):
    """Model for tracking daycare income"""
    source = models.CharField(max_length=255)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    date = models.DateField(default=timezone.now)
    category = models.CharField(
        max_length=50,
        choices=IncomeCategory.choices,
        default=IncomeCategory.OTHER
    )
    other_category = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Specify category when "Other" is selected'
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        get_user_model(),
        on_delete=models.SET_NULL,
        null=True,
        related_name='income_created'
    )

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name_plural = 'Income'
        indexes = [
            models.Index(fields=['-date']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return f"{self.source} - ${self.amount} ({self.date})"


class Profit(models.Model):
    """Model for tracking daycare profits (Income - Expenses)"""
    period = models.CharField(
        max_length=50,
        help_text="Period format: YYYY-MM or YYYY"
    )
    total_income = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    total_expenses = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    profit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Automatic calculation: Income - Expenses"
    )
    expense_count = models.IntegerField(default=0)
    income_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-period']
        verbose_name_plural = 'Profits'
        unique_together = ['period']
        indexes = [
            models.Index(fields=['-period']),
        ]

    def save(self, *args, **kwargs):
        """Auto-calculate profit when saving"""
        self.profit = self.total_income - self.total_expenses
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.period} - Profit: ${self.profit}"
