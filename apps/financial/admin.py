from django.contrib import admin
from .models import Expense, Income, Profit


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('name', 'amount', 'date', 'category', 'created_by', 'created_at')
    list_filter = ('category', 'date', 'created_at')
    search_fields = ('name', 'notes', 'other_category')
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'amount', 'date', 'category', 'other_category')
        }),
        ('Invoice', {
            'fields': ('invoice',),
            'classes': ('collapse',)
        }),
        ('Additional Details', {
            'fields': ('notes', 'created_by'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ('source', 'amount', 'date', 'category', 'created_by', 'created_at')
    list_filter = ('category', 'date', 'created_at')
    search_fields = ('source', 'notes', 'other_category')
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    fieldsets = (
        ('Basic Information', {
            'fields': ('source', 'amount', 'date', 'category', 'other_category')
        }),
        ('Additional Details', {
            'fields': ('notes', 'created_by'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Profit)
class ProfitAdmin(admin.ModelAdmin):
    list_display = ('period', 'total_income', 'total_expenses', 'profit', 'expense_count', 'income_count', 'created_at')
    list_filter = ('period', 'created_at')
    search_fields = ('period',)
    readonly_fields = ('profit', 'created_at', 'updated_at')
    fieldsets = (
        ('Period', {
            'fields': ('period',)
        }),
        ('Financial Data', {
            'fields': ('total_income', 'total_expenses', 'profit')
        }),
        ('Counts', {
            'fields': ('expense_count', 'income_count'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
