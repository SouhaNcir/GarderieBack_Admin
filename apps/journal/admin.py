from django.contrib import admin
from .models import (
    DailyJournal, Activity, ActivityPhoto,
    PhotoConsent, ChildPlanNotification
)


@admin.register(DailyJournal)
class DailyJournalAdmin(admin.ModelAdmin):
    list_display = ['date', 'created_by', 'activity_count', 'created_at']
    list_filter = ['date', 'created_by', 'created_at']
    search_fields = ['notes']
    readonly_fields = ['created_at', 'updated_at', 'date']
    fieldsets = (
        ('Journal Information', {
            'fields': ('date', 'notes', 'created_by')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def activity_count(self, obj):
        return obj.activities.count()
    activity_count.short_description = 'Activities'


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['title', 'child', 'journal', 'activity_type', 'approved', 'created_at']
    list_filter = ['approved', 'activity_type', 'journal', 'created_at']
    search_fields = ['title', 'description', 'child__first_name', 'child__last_name']
    readonly_fields = ['created_at', 'updated_at', 'photo_count']
    fieldsets = (
        ('Activity Details', {
            'fields': ('journal', 'child', 'title', 'description', 'activity_type')
        }),
        ('Approval', {
            'fields': ('approved',)
        }),
        ('Media', {
            'fields': ('photo_count',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['approve_activities']

    def photo_count(self, obj):
        return obj.photos.count()
    photo_count.short_description = 'Number of Photos'

    def approve_activities(self, request, queryset):
        updated = queryset.update(approved=True)
        self.message_user(request, f"{updated} activities were approved.")
    approve_activities.short_description = "Approve selected activities"


@admin.register(ActivityPhoto)
class ActivityPhotoAdmin(admin.ModelAdmin):
    list_display = ['activity', 'caption', 'uploaded_at', 'photo_preview']
    list_filter = ['uploaded_at', 'activity__journal__date']
    search_fields = ['caption', 'activity__title']
    readonly_fields = ['uploaded_at', 'photo_preview']
    fieldsets = (
        ('Photo Information', {
            'fields': ('activity', 'photo', 'caption')
        }),
        ('Preview', {
            'fields': ('photo_preview',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('uploaded_at',),
            'classes': ('collapse',)
        }),
    )

    def photo_preview(self, obj):
        if obj.photo:
            from django.utils.html import format_html
            return format_html(
                '<img src="{}" width="300" height="300" />',
                obj.photo.url
            )
        return "No photo"
    photo_preview.short_description = "Photo Preview"


@admin.register(PhotoConsent)
class PhotoConsentAdmin(admin.ModelAdmin):
    list_display = ['activity', 'child', 'approved_by_admin', 'parent_consent', 'approved_at']
    list_filter = ['approved_by_admin', 'parent_consent', 'approved_at']
    search_fields = ['child__first_name', 'child__last_name', 'activity__title']
    readonly_fields = ['created_at', 'updated_at', 'consent_status']
    fieldsets = (
        ('Consent Information', {
            'fields': ('activity', 'child')
        }),
        ('Approvals', {
            'fields': ('approved_by_admin', 'parent_consent', 'approved_at')
        }),
        ('Status', {
            'fields': ('consent_status',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['approve_by_admin']

    def consent_status(self, obj):
        admin_status = "✓ Admin Approved" if obj.approved_by_admin else "⚠ Pending Admin"
        parent_status = "✓ Parent Consented" if obj.parent_consent else "⚠ Pending Parent"
        return f"{admin_status} | {parent_status}"
    consent_status.short_description = "Consent Status"

    def approve_by_admin(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(approved_by_admin=True, approved_at=timezone.now())
        self.message_user(request, f"{updated} photo consents were approved by admin.")
    approve_by_admin.short_description = "Approve selected photos (admin)"


@admin.register(ChildPlanNotification)
class ChildPlanNotificationAdmin(admin.ModelAdmin):
    list_display = ['child', 'parent', 'title', 'is_read', 'sent_at', 'activity_count']
    list_filter = ['is_read', 'sent_at', 'journal__date']
    search_fields = ['child__first_name', 'child__last_name', 'parent__first_name', 'title']
    readonly_fields = ['sent_at', 'created_at', 'updated_at', 'read_at']
    fieldsets = (
        ('Notification Information', {
            'fields': ('child', 'parent', 'journal', 'title', 'message', 'activities')
        }),
        ('Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('Timestamps', {
            'fields': ('sent_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def activity_count(self, obj):
        return obj.activities.count()
    activity_count.short_description = 'Activities'
