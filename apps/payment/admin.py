from django.contrib import admin
from .models import Payment, PaymentPlan


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['reference_number', 'get_parent_name', 'amount', 'amount_paid', 'status', 'due_date', 'is_overdue']
    list_filter = ['status', 'payment_type', 'payment_method', 'due_date', 'created_at']
    search_fields = ['parent__user__first_name', 'parent__user__last_name', 'reference_number']
    readonly_fields = ['created_at', 'updated_at', 'is_overdue']
    date_hierarchy = 'due_date'
    
    fieldsets = (
        ('Parent & Child Information', {
            'fields': ('parent', 'child')
        }),
        ('Payment Details', {
            'fields': ('amount', 'amount_paid', 'payment_type', 'status')
        }),
        ('Payment Information', {
            'fields': ('payment_method', 'due_date', 'payment_date', 'reference_number')
        }),
        ('Additional Information', {
            'fields': ('description', 'notes', 'is_overdue')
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


@admin.register(PaymentPlan)
class PaymentPlanAdmin(admin.ModelAdmin):
    list_display = ['get_parent_name', 'amount', 'frequency', 'start_date', 'is_active']
    list_filter = ['is_active', 'frequency', 'start_date']
    search_fields = ['parent__user__first_name', 'parent__user__last_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Parent & Child Information', {
            'fields': ('parent', 'child')
        }),
        ('Plan Details', {
            'fields': ('amount', 'frequency', 'is_active')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Additional Information', {
            'fields': ('description',)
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
