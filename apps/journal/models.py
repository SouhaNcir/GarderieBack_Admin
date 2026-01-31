from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class DailyJournal(models.Model):
    """Global daily entry for daycare operations with notes and planned activities"""
    date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True, help_text="Daily notes and observations")
    created_by = models.ForeignKey(
        'staff.Staff',
        on_delete=models.SET_NULL,
        null=True,
        related_name='daily_journals'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'daily_journals'
        ordering = ['-date']
        verbose_name = 'Daily Journal'
        verbose_name_plural = 'Daily Journals'

    def __str__(self):
        return f"Daily Journal - {self.date}"


class Activity(models.Model):
    """Individual activities within a journal entry, linked to specific children"""
    journal = models.ForeignKey(
        DailyJournal,
        on_delete=models.CASCADE,
        related_name='activities'
    )
    child = models.ForeignKey(
        'children.Child',
        on_delete=models.CASCADE,
        related_name='activities'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    activity_type = models.CharField(
        max_length=50,
        choices=[
            ('educational', 'Educational'),
            ('play', 'Play'),
            ('meal', 'Meal'),
            ('rest', 'Rest'),
            ('other', 'Other'),
        ],
        default='other'
    )
    approved = models.BooleanField(default=False, help_text="Approved by admin for parent viewing")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'activities'
        ordering = ['-created_at']
        verbose_name = 'Activity'
        verbose_name_plural = 'Activities'

    def __str__(self):
        return f"{self.title} - {self.child.get_full_name()}"


class ActivityPhoto(models.Model):
    """Photos associated with activities for documentation and parent communication"""
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    photo = models.ImageField(
        upload_to='activities/%Y/%m/%d/',
        help_text="Activity photo"
    )
    caption = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activity_photos'
        ordering = ['-uploaded_at']
        verbose_name = 'Activity Photo'
        verbose_name_plural = 'Activity Photos'

    def __str__(self):
        return f"Photo for {self.activity.title}"


class PhotoConsent(models.Model):
    """Manages photo consent and approval for each activity"""
    activity = models.OneToOneField(
        Activity,
        on_delete=models.CASCADE,
        related_name='photo_consent'
    )
    child = models.ForeignKey(
        'children.Child',
        on_delete=models.CASCADE,
        related_name='photo_consents'
    )
    approved_by_admin = models.BooleanField(
        default=False,
        help_text="Admin approval for photo visibility to parents"
    )
    parent_consent = models.BooleanField(
        default=False,
        help_text="Parent consent for photo sharing"
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'photo_consents'
        verbose_name = 'Photo Consent'
        verbose_name_plural = 'Photo Consents'

    def __str__(self):
        return f"Photo Consent - {self.activity.title}"


class ChildPlanNotification(models.Model):
    """Notifications sent to parents about their child's daily plan and approved activities"""
    child = models.ForeignKey(
        'children.Child',
        on_delete=models.CASCADE,
        related_name='plan_notifications'
    )
    parent = models.ForeignKey(
        'parents.Parent',
        on_delete=models.CASCADE,
        related_name='plan_notifications'
    )
    journal = models.ForeignKey(
        DailyJournal,
        on_delete=models.CASCADE,
        related_name='parent_notifications'
    )
    activities = models.ManyToManyField(
        Activity,
        related_name='notifications',
        help_text="Approved activities included in this notification"
    )
    title = models.CharField(max_length=255, default="Daily Plan Update")
    message = models.TextField(help_text="Notification message content")
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'child_plan_notifications'
        ordering = ['-sent_at']
        verbose_name = 'Child Plan Notification'
        verbose_name_plural = 'Child Plan Notifications'

    def __str__(self):
        return f"Notification for {self.child.get_full_name()} - {self.sent_at.date()}"