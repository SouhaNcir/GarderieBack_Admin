from django.contrib import admin
from .models import ChildAttendance, StaffAttendance


@admin.register(ChildAttendance)
class ChildAttendanceAdmin(admin.ModelAdmin):
    list_display = ['get_child_name', 'date', 'status', 'arrival_time', 'departure_time', 'created_at']
    list_filter = ['status', 'date', 'child__group_ref']
    search_fields = ['child__first_name', 'child__last_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Child Information', {
            'fields': ('child',)
        }),
        ('Attendance Details', {
            'fields': ('date', 'status', 'arrival_time', 'departure_time')
        }),
        ('Absence Information', {
            'fields': ('absence_reason',)
        }),
        ('Additional Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_child_name(self, obj):
        return f"{obj.child.first_name} {obj.child.last_name}"
    get_child_name.short_description = "Child"


@admin.register(StaffAttendance)
class StaffAttendanceAdmin(admin.ModelAdmin):
    list_display = ['get_staff_name', 'date', 'status', 'arrival_time', 'departure_time', 'created_at']
    list_filter = ['status', 'date', 'staff__role']
    search_fields = ['staff__first_name', 'staff__last_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Staff Information', {
            'fields': ('staff',)
        }),
        ('Attendance Details', {
            'fields': ('date', 'status', 'arrival_time', 'departure_time')
        }),
        ('Absence Information', {
            'fields': ('absence_reason',)
        }),
        ('Additional Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_staff_name(self, obj):
        return f"{obj.staff.first_name} {obj.staff.last_name}"
    get_staff_name.short_description = "Staff Member"
