from rest_framework import serializers
from .models import (
    DailyJournal, Activity, ActivityPhoto, 
    PhotoConsent, ChildPlanNotification
)
from apps.staff.models import Staff
from apps.children.models import Child
from apps.parents.models import Parent


class StaffSimpleSerializer(serializers.ModelSerializer):
    """Simple staff serializer for nested relationships"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = Staff
        fields = ['id', 'full_name', 'role', 'email']


class ChildSimpleSerializer(serializers.ModelSerializer):
    """Simple child serializer for nested relationships"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    age = serializers.SerializerMethodField()

    class Meta:
        model = Child
        fields = ['id', 'full_name', 'age', 'group']

    def get_age(self, obj):
        return obj.age


class ParentSimpleSerializer(serializers.ModelSerializer):
    """Simple parent serializer for nested relationships"""
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = Parent
        fields = ['id', 'full_name', 'email', 'phone_number']


class ActivityPhotoSerializer(serializers.ModelSerializer):
    """Serializer for activity photos"""
    
    class Meta:
        model = ActivityPhoto
        fields = ['id', 'photo', 'caption', 'uploaded_at']
        read_only_fields = ['uploaded_at']


class PhotoConsentSerializer(serializers.ModelSerializer):
    """Serializer for photo consent management"""
    child = ChildSimpleSerializer(read_only=True)
    
    class Meta:
        model = PhotoConsent
        fields = [
            'id', 'activity', 'child', 'approved_by_admin',
            'parent_consent', 'approved_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'approved_at']


class ActivitySerializer(serializers.ModelSerializer):
    """Serializer for activities with nested photos and consent"""
    child = ChildSimpleSerializer(read_only=True)
    photos = ActivityPhotoSerializer(many=True, read_only=True)
    photo_consent = PhotoConsentSerializer(read_only=True)
    photo_files = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
        help_text="List of photos to upload for this activity"
    )

    class Meta:
        model = Activity
        fields = [
            'id', 'journal', 'child', 'title', 'description',
            'activity_type', 'approved', 'photos', 'photo_consent',
            'photo_files', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def create(self, validated_data):
        """Create activity with optional photos"""
        photo_files = validated_data.pop('photo_files', [])
        activity = Activity.objects.create(**validated_data)

        # Create photo records if provided
        for photo_file in photo_files:
            ActivityPhoto.objects.create(
                activity=activity,
                photo=photo_file
            )

        return activity


class ActivityDetailedSerializer(ActivitySerializer):
    """Detailed activity serializer with all nested information"""
    photo_consent_details = serializers.SerializerMethodField()

    class Meta(ActivitySerializer.Meta):
        fields = ActivitySerializer.Meta.fields + ['photo_consent_details']

    def get_photo_consent_details(self, obj):
        """Get detailed photo consent information"""
        if hasattr(obj, 'photo_consent'):
            return PhotoConsentSerializer(obj.photo_consent).data
        return None


class DailyJournalSerializer(serializers.ModelSerializer):
    """Serializer for daily journal entries"""
    created_by = StaffSimpleSerializer(read_only=True)
    activities = ActivitySerializer(many=True, read_only=True)
    
    class Meta:
        model = DailyJournal
        fields = [
            'id', 'date', 'notes', 'created_by',
            'activities', 'created_at', 'updated_at'
        ]
        read_only_fields = ['date', 'created_at', 'updated_at']


class DailyJournalDetailedSerializer(DailyJournalSerializer):
    """Detailed daily journal with full activity information"""
    activities = ActivityDetailedSerializer(many=True, read_only=True)
    activity_count = serializers.SerializerMethodField()
    approved_activities_count = serializers.SerializerMethodField()

    class Meta(DailyJournalSerializer.Meta):
        fields = DailyJournalSerializer.Meta.fields + [
            'activity_count', 'approved_activities_count'
        ]

    def get_activity_count(self, obj):
        return obj.activities.count()

    def get_approved_activities_count(self, obj):
        return obj.activities.filter(approved=True).count()


class ChildPlanNotificationSerializer(serializers.ModelSerializer):
    """Serializer for parent notifications about child's daily plan"""
    child = ChildSimpleSerializer(read_only=True)
    parent = ParentSimpleSerializer(read_only=True)
    journal_info = serializers.SerializerMethodField()
    activities = ActivitySerializer(many=True, read_only=True)

    class Meta:
        model = ChildPlanNotification
        fields = [
            'id', 'child', 'parent', 'journal', 'journal_info',
            'title', 'message', 'activities', 'is_read', 'read_at',
            'sent_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'sent_at', 'created_at', 'updated_at', 'read_at'
        ]

    def get_journal_info(self, obj):
        """Get basic journal information"""
        return {
            'id': obj.journal.id,
            'date': obj.journal.date,
            'notes': obj.journal.notes
        }


class ChildPlanNotificationDetailedSerializer(ChildPlanNotificationSerializer):
    """Detailed notification serializer with full activity details"""
    activities = ActivityDetailedSerializer(many=True, read_only=True)


class DailyJournalCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating daily journal entries"""
    
    class Meta:
        model = DailyJournal
        fields = ['id', 'notes']

    def create(self, validated_data):
        # Set the current user's staff profile as creator
        request = self.context.get('request')
        if request and request.user:
            try:
                staff = Staff.objects.get(user=request.user)
                validated_data['created_by'] = staff
            except Staff.DoesNotExist:
                raise serializers.ValidationError(
                    "User must have a staff profile to create journal entries"
                )
        return super().create(validated_data)


class ActivityApprovalSerializer(serializers.ModelSerializer):
    """Serializer for approving activities by admin"""
    
    class Meta:
        model = Activity
        fields = ['id', 'approved']


class PhotoConsentApprovalSerializer(serializers.ModelSerializer):
    """Serializer for managing photo consent"""
    
    class Meta:
        model = PhotoConsent
        fields = [
            'id', 'approved_by_admin', 'parent_consent', 'approved_at'
        ]

    def update(self, instance, validated_data):
        instance.approved_by_admin = validated_data.get(
            'approved_by_admin', instance.approved_by_admin
        )
        instance.parent_consent = validated_data.get(
            'parent_consent', instance.parent_consent
        )
        
        from django.utils import timezone
        if instance.approved_by_admin or instance.parent_consent:
            instance.approved_at = timezone.now()
        
        instance.save()
        return instance


class BulkActivityApprovalSerializer(serializers.Serializer):
    """Serializer for bulk approving activities"""
    activity_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text="List of activity IDs to approve"
    )


class NotificationMarkReadSerializer(serializers.Serializer):
    """Serializer for marking notifications as read"""
    notification_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text="List of notification IDs to mark as read"
    )

