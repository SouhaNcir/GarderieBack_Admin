from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import datetime, timedelta

User = get_user_model()


class Message(models.Model):
    """Direct messaging system for admins to communicate with parents and staff"""
    
    MESSAGE_TYPE_CHOICES = [
        ('global', 'Global (All Users)'),
        ('parent', 'Targeted Parent'),
        ('group', 'Targeted Group'),
        ('staff', 'Staff Only'),
    ]

    title = models.CharField(
        max_length=255,
        help_text="Subject of the message"
    )
    content = models.TextField(
        help_text="Message content"
    )
    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPE_CHOICES,
        default='global'
    )
    created_by = models.ForeignKey(
        'staff.Staff',
        on_delete=models.SET_NULL,
        null=True,
        related_name='messages_created',
        help_text="Staff member who created the message"
    )
    
    # Targeting fields (used based on message_type)
    target_parent = models.ForeignKey(
        'parents.Parent',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='targeted_messages',
        help_text="Parent recipient if message_type='parent'"
    )
    target_group = models.CharField(
        max_length=100,
        blank=True,
        help_text="Group name if message_type='group' (e.g., 'Toddlers', 'Preschool')"
    )
    
    published_at = models.DateTimeField(
        default=timezone.now,
        help_text="When the message is/was published"
    )
    is_pinned = models.BooleanField(
        default=False,
        help_text="Pin important messages to top"
    )
    is_archived = models.BooleanField(
        default=False,
        help_text="Archive old messages"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'messages'
        ordering = ['-is_pinned', '-published_at']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        indexes = [
            models.Index(fields=['message_type', '-published_at']),
            models.Index(fields=['target_parent', '-published_at']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_message_type_display()})"

    def get_recipient_count(self):
        """Count how many users will receive this message"""
        if self.message_type == 'global':
            return User.objects.filter(is_active=True).count()
        elif self.message_type == 'parent' and self.target_parent:
            return 1
        elif self.message_type == 'group':
            from apps.children.models import Child
            return Child.objects.filter(group=self.target_group).count()
        elif self.message_type == 'staff':
            from apps.staff.models import Staff
            return Staff.objects.filter(is_active=True).count()
        return 0


class Announcement(models.Model):
    """Public announcements for closures, events, and important notices"""
    
    ANNOUNCEMENT_TYPE_CHOICES = [
        ('closure', 'Closure Notice'),
        ('event', 'Event'),
        ('maintenance', 'Maintenance'),
        ('policy', 'Policy Change'),
        ('holiday', 'Holiday'),
        ('alert', 'Important Alert'),
        ('other', 'Other'),
    ]

    title = models.CharField(
        max_length=255,
        help_text="Announcement title"
    )
    content = models.TextField(
        help_text="Announcement details"
    )
    announcement_type = models.CharField(
        max_length=20,
        choices=ANNOUNCEMENT_TYPE_CHOICES,
        default='other'
    )
    published_by = models.ForeignKey(
        'staff.Staff',
        on_delete=models.SET_NULL,
        null=True,
        related_name='announcements_created'
    )
    
    start_date = models.DateTimeField(
        help_text="When the announcement starts (e.g., closure begins)"
    )
    end_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the announcement ends (optional)"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Make announcement visible on dashboards"
    )
    priority = models.IntegerField(
        default=0,
        choices=[(0, 'Low'), (1, 'Medium'), (2, 'High'), (3, 'Critical')],
        help_text="Display priority - higher priority shows first"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'announcements'
        ordering = ['-priority', '-start_date']
        verbose_name = 'Announcement'
        verbose_name_plural = 'Announcements'
        indexes = [
            models.Index(fields=['is_active', '-start_date']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_announcement_type_display()})"

    @property
    def is_current(self):
        """Check if announcement is currently active"""
        if not self.is_active or not self.start_date:
            return False
        now = timezone.now()
        return self.start_date <= now and (
            self.end_date is None or now <= self.end_date
        )


class WeeklyEvent(models.Model):
    """Weekly events visible to parents"""
    
    title = models.CharField(
        max_length=255,
        help_text="Event name (e.g., 'Field Trip', 'Art Class')"
    )
    description = models.TextField(
        blank=True,
        help_text="Event details and description"
    )
    
    start_date = models.DateField(
        help_text="Event start date"
    )
    start_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Event start time (optional)"
    )
    
    end_date = models.DateField(
        null=True,
        blank=True,
        help_text="Event end date if multi-day"
    )
    end_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Event end time (optional)"
    )
    
    location = models.CharField(
        max_length=255,
        blank=True,
        help_text="Event location"
    )
    
    target_group = models.CharField(
        max_length=100,
        blank=True,
        help_text="Group(s) this event applies to (blank = all groups)"
    )
    
    created_by = models.ForeignKey(
        'staff.Staff',
        on_delete=models.SET_NULL,
        null=True,
        related_name='weekly_events_created'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Show this event to parents"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'weekly_events'
        ordering = ['start_date', 'start_time']
        verbose_name = 'Weekly Event'
        verbose_name_plural = 'Weekly Events'
        indexes = [
            models.Index(fields=['start_date', 'is_active']),
        ]

    def __str__(self):
        return f"{self.title} ({self.start_date})"

    @property
    def is_all_day(self):
        """Check if event is all-day"""
        return self.start_time is None and self.end_time is None

    @property
    def duration_days(self):
        """Get number of days event spans"""
        if self.end_date:
            return (self.end_date - self.start_date).days + 1
        return 1


class Notification(models.Model):
    """In-app notifications for messages, announcements, and events"""
    
    NOTIFICATION_TYPE_CHOICES = [
        ('message', 'New Message'),
        ('announcement', 'Announcement'),
        ('event', 'Event'),
        ('system', 'System Notification'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPE_CHOICES,
        default='system'
    )
    
    title = models.CharField(max_length=255)
    message = models.TextField()
    
    # Content references
    related_message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    related_announcement = models.ForeignKey(
        Announcement,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    related_event = models.ForeignKey(
        WeeklyEvent,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    is_read = models.BooleanField(
        default=False,
        help_text="Has user seen this notification"
    )
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When user read the notification"
    )
    
    # Action URL (optional, for redirecting to relevant page)
    action_url = models.CharField(
        max_length=500,
        blank=True,
        help_text="URL to navigate to when notification is clicked"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-is_read', '-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        indexes = [
            models.Index(fields=['user', '-is_read', '-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.user.username}"

    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()


class MessageRecipient(models.Model):
    """Track which users have received and read messages"""
    
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='recipients'
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages'
    )
    
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'message_recipients'
        unique_together = ['message', 'recipient']
        verbose_name = 'Message Recipient'
        verbose_name_plural = 'Message Recipients'

    def __str__(self):
        return f"{self.message.title} → {self.recipient.username}"

    def mark_as_read(self):
        """Mark message as read by recipient"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()
