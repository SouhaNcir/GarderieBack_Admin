from django.contrib import admin
from .models import Staff


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'role', 'phone_number', 'email', 'monthly_salary', 'is_active', 'assigned_children_count']
    list_filter = ['role', 'is_active', 'hire_date']
    search_fields = ['last_name', 'first_name', 'email', 'phone_number']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'hire_date'

    fieldsets = (
        ('Personal Information', {
            'fields': ('last_name', 'first_name', 'email', 'phone_number')
        }),
        ('Address', {
            'fields': ('street_address', 'city', 'state', 'postal_code')
        }),
        ('Identification & Documents', {
            'fields': ('cin_card', 'passport_number', 'cv', 'certificate', 'diploma')
        }),
        ('Employment', {
            'fields': ('role', 'hire_date', 'groups', 'monthly_salary')
        }),
        ('Emergency Contacts', {
            'fields': ('emergency_contacts',)
        }),
        ('Status', {
            'fields': ('user', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def assigned_children_count(self, obj):
        return obj.assigned_children_count
    assigned_children_count.short_description = 'Children'
