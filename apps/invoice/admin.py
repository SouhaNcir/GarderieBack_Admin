from django.contrib import admin
from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1
    fields = ['description', 'quantity', 'unit_price', 'amount']
    readonly_fields = ['amount']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'get_parent_name', 'issue_date', 'due_date', 'total', 'status', 'is_overdue']
    list_filter = ['status', 'issue_date', 'due_date']
    search_fields = ['invoice_number', 'parent__first_name', 'parent__last_name']
    readonly_fields = ['created_at', 'updated_at', 'balance', 'is_overdue']
    date_hierarchy = 'issue_date'
    inlines = [InvoiceItemInline]
    
    fieldsets = (
        ('Invoice Information', {
            'fields': ('invoice_number', 'status')
        }),
        ('Client Information', {
            'fields': ('parent', 'child')
        }),
        ('Dates', {
            'fields': ('issue_date', 'due_date', 'payment_date')
        }),
        ('Amounts', {
            'fields': ('subtotal', 'tax_rate', 'tax_amount', 'total', 'paid_amount', 'balance')
        }),
        ('Additional Information', {
            'fields': ('notes', 'terms', 'is_overdue')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_parent_name(self, obj):
        if obj.parent:
            return f"{obj.parent.first_name} {obj.parent.last_name}"
        return "No Parent"
    get_parent_name.short_description = "Parent"
    
    def is_overdue(self, obj):
        return obj.is_overdue
    is_overdue.short_description = "Overdue"
    is_overdue.boolean = True
