from django.contrib import admin
from django.utils.html import format_html
from .models import Message, Announcement, WeeklyEvent, Notification, MessageRecipient


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['title', 'message_type', 'recipient_count', 'created_by', 'is_pinned', 'published_at']
    list_filter = ['message_type', 'is_pinned', 'is_archived', 'published_at']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at', 'recipient_count_display']
    
    fieldsets = (
        ('Message Information', {
            'fields': ('title', 'content', 'message_type', 'created_by')
        }),
        ('Target Audience', {
            'fields': ('target_parent', 'target_group')
        }),
        ('Publishing', {
            'fields': ('published_at', 'is_pinned', 'is_archived')
        }),
        ('Statistics', {
            'fields': ('recipient_count_display',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def recipient_count(self, obj):
        count = obj.get_recipient_count()
        return format_html(f'<span style="color: #417690;">{count}</span>')
    recipient_count.short_description = 'Recipients'
    
    def recipient_count_display(self, obj):
        return f"{obj.get_recipient_count()} users will receive this message"
    recipient_count_display.short_description = "Recipient Count"


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'announcement_type', 'priority_display', 'is_current_display', 'is_active', 'start_date']
    list_filter = ['announcement_type', 'priority', 'is_active', 'start_date']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at', 'is_current_display']
    
    fieldsets = (
        ('Announcement Information', {
            'fields': ('title', 'content', 'announcement_type')
        }),
        ('Publishing', {
            'fields': ('published_by', 'is_active', 'priority')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Status', {
            'fields': ('is_current_display',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_announcements', 'deactivate_announcements', 'set_priority_high']
    
    def priority_display(self, obj):
        priority_colors = {0: '#cccccc', 1: '#ffcc00', 2: '#ff9900', 3: '#ff0000'}
        priority_labels = {0: 'Low', 1: 'Medium', 2: 'High', 3: 'Critical'}
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            priority_colors.get(obj.priority, '#000000'),
            priority_labels.get(obj.priority, 'Unknown')
        )
    priority_display.short_description = 'Priority'
    
    def is_current_display(self, obj):
        status = '✓ Currently Active' if obj.is_current else '✗ Not Active'
        color = '#28a745' if obj.is_current else '#dc3545'
        return format_html('<span style="color: {};">{}</span>', color, status)
    is_current_display.short_description = "Current Status"
    
    def activate_announcements(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f"{count} announcements activated.")
    activate_announcements.short_description = "Activate selected announcements"
    
    def deactivate_announcements(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"{count} announcements deactivated.")
    deactivate_announcements.short_description = "Deactivate selected announcements"
    
    def set_priority_high(self, request, queryset):
        count = queryset.update(priority=2)
        self.message_user(request, f"{count} announcements set to high priority.")
    set_priority_high.short_description = "Set priority to High"


@admin.register(WeeklyEvent)
class WeeklyEventAdmin(admin.ModelAdmin):
    list_display = ['title', 'start_date', 'duration_display', 'target_group', 'created_by', 'is_active']
    list_filter = ['start_date', 'target_group', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'location']
    readonly_fields = ['created_at', 'updated_at', 'duration_display']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Event Information', {
            'fields': ('title', 'description', 'location')
        }),
        ('Schedule', {
            'fields': ('start_date', 'start_time', 'end_date', 'end_time', 'duration_display')
        }),
        ('Target Audience', {
            'fields': ('target_group',),
            'description': 'Leave blank for all groups'
        }),
        ('Publishing', {
            'fields': ('created_by', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_events', 'deactivate_events']
    
    def duration_display(self, obj):
        if obj.end_date:
            days = obj.duration_days
            return f"{days} day(s)" if days > 1 else "All day event"
        return "Single day"
    duration_display.short_description = "Duration"
    
    def activate_events(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f"{count} events activated.")
    activate_events.short_description = "Activate selected events"
    
    def deactivate_events(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"{count} events deactivated.")
    deactivate_events.short_description = "Deactivate selected events"


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'notification_type', 'read_status', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['title', 'message', 'user__username']
    readonly_fields = ['created_at', 'read_at', 'content_display']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Notification Information', {
            'fields': ('user', 'notification_type', 'title', 'content_display')
        }),
        ('Related Content', {
            'fields': ('related_message', 'related_announcement', 'related_event'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_read', 'read_at', 'action_url')
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def read_status(self, obj):
        if obj.is_read:
            return format_html('<span style="color: #cccccc;">✓ Read</span>')
        return format_html('<span style="color: #ff9900; font-weight: bold;">✉ Unread</span>')
    read_status.short_description = "Status"
    
    def content_display(self, obj):
        return obj.message[:200] + '...' if len(obj.message) > 200 else obj.message
    content_display.short_description = "Message"


@admin.register(MessageRecipient)
class MessageRecipientAdmin(admin.ModelAdmin):
    list_display = ['message', 'recipient', 'read_status', 'read_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['message__title', 'recipient__username']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Recipient Information', {
            'fields': ('message', 'recipient')
        }),
        ('Read Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def read_status(self, obj):
        if obj.is_read:
            return format_html('<span style="color: #28a745;">✓ Read ({0})</span>', obj.read_at.strftime('%Y-%m-%d %H:%M') if obj.read_at else 'N/A')
        return format_html('<span style="color: #ff9900;">⏳ Unread</span>')
    read_status.short_description = "Status"
