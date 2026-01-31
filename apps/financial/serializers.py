from rest_framework import serializers
from .models import Expense, Income, ExpenseCategory, IncomeCategory, Profit
from django.contrib.auth import get_user_model


class ExpenseSerializer(serializers.ModelSerializer):
    """Serializer for Expense model with file handling"""
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    invoice_url = serializers.SerializerMethodField()

    class Meta:
        model = Expense
        fields = [
            'id', 'name', 'amount', 'date', 'category', 'category_display',
            'other_category', 'invoice', 'invoice_url', 'notes', 'created_at', 'updated_at', 'created_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by_name']

    def get_invoice_url(self, obj):
        """Return the full URL for the invoice file if it exists"""
        if obj.invoice:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.invoice.url)
            return obj.invoice.url
        return None

    def validate_amount(self, value):
        """Validate that amount is positive"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_date(self, value):
        """Validate that date is not in the future"""
        from django.utils import timezone
        if value > timezone.now().date():
            raise serializers.ValidationError("Date cannot be in the future.")
        return value


class IncomeSerializer(serializers.ModelSerializer):
    """Serializer for Income model"""
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = Income
        fields = [
            'id', 'source', 'amount', 'date', 'category', 'category_display',
            'other_category', 'notes', 'created_at', 'updated_at', 'created_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by_name']

    def validate_amount(self, value):
        """Validate that amount is positive"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_date(self, value):
        """Validate that date is not in the future"""
        from django.utils import timezone
        if value > timezone.now().date():
            raise serializers.ValidationError("Date cannot be in the future.")
        return value


class FinancialSummarySerializer(serializers.Serializer):
    """Serializer for financial summary/analytics"""
    period = serializers.CharField(help_text="Period format: YYYY-MM or YYYY")
    total_expenses = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_income = serializers.DecimalField(max_digits=10, decimal_places=2)
    profit = serializers.DecimalField(max_digits=10, decimal_places=2)
    expense_count = serializers.IntegerField()
    income_count = serializers.IntegerField()
    expenses_by_category = serializers.DictField(
        child=serializers.DecimalField(max_digits=10, decimal_places=2),
        help_text="Breakdown of expenses by category"
    )
    income_by_category = serializers.DictField(
        child=serializers.DecimalField(max_digits=10, decimal_places=2),
        help_text="Breakdown of income by category"
    )


class ProfitSerializer(serializers.ModelSerializer):
    """Serializer for Profit model"""
    
    class Meta:
        model = Profit
        fields = [
            'id', 'period', 'total_income', 'total_expenses', 'profit',
            'expense_count', 'income_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'profit', 'created_at', 'updated_at']


class FinancialOverviewSerializer(serializers.Serializer):
    """Serializer for financial overview with totals"""
    total_all_expenses = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_all_income = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_profit = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_expense_count = serializers.IntegerField()
    total_income_count = serializers.IntegerField()
