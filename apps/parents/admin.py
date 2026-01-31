from django.contrib import admin
from .models import Parent


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'email', 'phone_number', 'is_active', 'children_count']
    list_filter = ['is_active', 'created_at']
    search_fields = ['last_name', 'first_name', 'email', 'phone_number']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Personal Information', {
            'fields': ('last_name', 'first_name', 'email', 'phone_number')
        }),
        ('Address & Emergency', {
            'fields': ('address', 'emergency_contact', 'emergency_phone')
        }),
        ('Status', {
            'fields': ('user', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def children_count(self, obj):
        return obj.children.count()
    children_count.short_description = 'Children'
