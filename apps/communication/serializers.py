from rest_framework import serializers
from .models import Message, Announcement, WeeklyEvent, Notification, MessageRecipient
from apps.staff.models import Staff
from apps.parents.models import Parent


class StaffSimpleSerializer(serializers.ModelSerializer):
    """Simple staff serializer for nested relationships"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = Staff
        fields = ['id', 'full_name', 'role', 'email']


class ParentSimpleSerializer(serializers.ModelSerializer):
    """Simple parent serializer for nested relationships"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = Parent
        fields = ['id', 'full_name', 'email']


class MessageRecipientSerializer(serializers.ModelSerializer):
    """Serializer for message recipients"""
    recipient_username = serializers.CharField(source='recipient.username', read_only=True)
    recipient_full_name = serializers.CharField(
        source='recipient.first_name',
        read_only=True
    )

    class Meta:
        model = MessageRecipient
        fields = ['id', 'recipient', 'recipient_username', 'recipient_full_name', 
                  'is_read', 'read_at']
        read_only_fields = ['recipient', 'is_read', 'read_at']


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for messages"""
    created_by = StaffSimpleSerializer(read_only=True)
    target_parent = ParentSimpleSerializer(read_only=True, allow_null=True)
    target_parent_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    recipient_count = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            'id', 'title', 'content', 'message_type', 'created_by',
            'target_parent', 'target_parent_id', 'target_group',
            'published_at', 'is_pinned', 'is_archived',
            'recipient_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_recipient_count(self, obj):
        return obj.get_recipient_count()

    def create(self, validated_data):
        # Set created_by from request user
        request = self.context.get('request')
        if request and request.user:
            try:
                staff = Staff.objects.get(user=request.user)
                validated_data['created_by'] = staff
            except Staff.DoesNotExist:
                raise serializers.ValidationError(
                    "User must have a staff profile to create messages"
                )
        return super().create(validated_data)


class AnnouncementSerializer(serializers.ModelSerializer):
    """Serializer for announcements"""
    published_by = StaffSimpleSerializer(read_only=True)
    is_current = serializers.BooleanField(read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id', 'title', 'content', 'announcement_type',
            'published_by', 'start_date', 'end_date',
            'is_active', 'priority', 'is_current',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'is_current']

    def create(self, validated_data):
        # Set published_by from request user
        request = self.context.get('request')
        if request and request.user:
            try:
                staff = Staff.objects.get(user=request.user)
                validated_data['published_by'] = staff
            except Staff.DoesNotExist:
                raise serializers.ValidationError(
                    "User must have a staff profile to create announcements"
                )
        return super().create(validated_data)


class WeeklyEventSerializer(serializers.ModelSerializer):
    """Serializer for weekly events"""
    created_by = StaffSimpleSerializer(read_only=True)
    is_all_day = serializers.BooleanField(read_only=True)
    duration_days = serializers.IntegerField(read_only=True)

    class Meta:
        model = WeeklyEvent
        fields = [
            'id', 'title', 'description', 'start_date', 'start_time',
            'end_date', 'end_time', 'location', 'target_group',
            'created_by', 'is_active', 'is_all_day', 'duration_days',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'is_all_day', 'duration_days']

    def create(self, validated_data):
        # Set created_by from request user
        request = self.context.get('request')
        if request and request.user:
            try:
                staff = Staff.objects.get(user=request.user)
                validated_data['created_by'] = staff
            except Staff.DoesNotExist:
                raise serializers.ValidationError(
                    "User must have a staff profile to create events"
                )
        return super().create(validated_data)


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for notifications"""
    related_message = MessageSerializer(read_only=True)
    related_announcement = AnnouncementSerializer(read_only=True)
    related_event = WeeklyEventSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'notification_type', 'title', 'message',
            'related_message', 'related_announcement', 'related_event',
            'is_read', 'read_at', 'action_url', 'created_at'
        ]
        read_only_fields = ['notification_type', 'title', 'message', 
                           'read_at', 'action_url', 'created_at']


class NotificationDetailSerializer(NotificationSerializer):
    """Detailed notification serializer with full nested content"""
    pass


class MessageDetailedSerializer(MessageSerializer):
    """Detailed message serializer with recipient information"""
    recipients = serializers.SerializerMethodField()

    class Meta(MessageSerializer.Meta):
        fields = MessageSerializer.Meta.fields + ['recipients']

    def get_recipients(self, obj):
        recipients = obj.recipients.all()
        return MessageRecipientSerializer(recipients, many=True).data


class BulkMessageSerializer(serializers.Serializer):
    """Serializer for sending bulk messages"""
    title = serializers.CharField(max_length=255)
    content = serializers.CharField()
    message_type = serializers.ChoiceField(
        choices=['global', 'parent', 'group', 'staff']
    )
    target_parent_id = serializers.IntegerField(required=False, allow_null=True)
    target_group = serializers.CharField(max_length=100, required=False, allow_blank=True)
    published_at = serializers.DateTimeField(required=False)
    is_pinned = serializers.BooleanField(default=False)


class BulkAnnouncementSerializer(serializers.Serializer):
    """Serializer for bulk announcement operations"""
    announcement_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text="List of announcement IDs to operate on"
    )
    action = serializers.ChoiceField(
        choices=['activate', 'deactivate', 'delete', 'prioritize'],
        help_text="Action to perform on announcements"
    )
    priority = serializers.IntegerField(required=False, help_text="New priority level")


class WeekViewSerializer(serializers.Serializer):
    """Serializer for week view data"""
    week_start = serializers.DateField()
    week_end = serializers.DateField()
    events = WeeklyEventSerializer(many=True)
    announcements = AnnouncementSerializer(many=True)


class NotificationPreferencesSerializer(serializers.Serializer):
    """Serializer for notification preferences"""
    user_id = serializers.IntegerField()
    receive_messages = serializers.BooleanField(default=True)
    receive_announcements = serializers.BooleanField(default=True)
    receive_events = serializers.BooleanField(default=True)
    email_notifications = serializers.BooleanField(default=False)


class QuickStatsSerializer(serializers.Serializer):
    """Serializer for communication statistics"""
    total_messages = serializers.IntegerField()
    unread_messages = serializers.IntegerField()
    active_announcements = serializers.IntegerField()
    upcoming_events = serializers.IntegerField()
    unread_notifications = serializers.IntegerField()
