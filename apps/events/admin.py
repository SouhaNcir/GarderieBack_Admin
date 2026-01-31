from django.contrib import admin
from .models import Event, EventReminder


class EventReminderInline(admin.StackedInline):
    model = EventReminder
    extra = 0
    fields = ['reminder_period', 'reminder_time', 'is_enabled']


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_date', 'frequency', 'participation_type', 'price_per_child', 'created_at']
    list_filter = ['event_date', 'frequency', 'participation_type', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [EventReminderInline]
    
    fieldsets = (
        ('General Information', {
            'fields': ('title', 'description', 'event_date')
        }),
        ('Event Details', {
            'fields': ('frequency', 'participation_type', 'price_per_child', 'poster')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(EventReminder)
class EventReminderAdmin(admin.ModelAdmin):
    list_display = ['event', 'reminder_period', 'reminder_time', 'is_enabled']
    list_filter = ['reminder_period', 'is_enabled', 'created_at']
    search_fields = ['event__title']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Event', {
            'fields': ('event',)
        }),
        ('Reminder Settings', {
            'fields': ('reminder_period', 'reminder_time', 'is_enabled')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
