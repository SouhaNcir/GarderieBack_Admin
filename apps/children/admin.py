from django.contrib import admin
from .models import (
    Child,
)


@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ['photo','last_name', 'first_name', 'gender', 'birth_date', 'parent', 'educator', 'group', 'is_active']
    list_filter = ['gender', 'group', 'is_active', 'registration_date']
    search_fields = ['last_name', 'first_name', 'parent__last_name', 'parent__first_name']
    readonly_fields = ['registration_date', 'created_at', 'updated_at']
    date_hierarchy = 'birth_date'
    inlines = []

    fieldsets = (
        ('Personal Information', {
            'fields': ('last_name', 'first_name', 'birth_date', 'gender', 'photo')
        }),
        ('Assignments', {
            'fields': ('parent', 'educator', 'group')
        }),
        ('Documents', {
            'fields': ('birth_certificate', 'vaccination_record', 'health_insurance_document'),
            'classes': ('collapse',)
        }),
        ('Medical Information', {
            'fields': ('has_allergies', 'allergies', 'chronic_conditions', 'medical_notes'),
            'classes': ('collapse',)
        }),
        ('Primary Pediatrician', {
            'fields': ('pediatrician_name', 'pediatrician_clinic', 'pediatrician_phone'),
            'classes': ('collapse',)
        }),
        ('Medical Data (per-child)', {
            'fields': ('medications',),
            'classes': ('collapse',)
        }),
        ('Dietary', {
            'fields': ('dietary_preference', 'dietary_instructions'),
            'classes': ('collapse',)
        }),
        ('Emergency Contacts', {
            'fields': ('emergency_contacts',),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('registration_date', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    

