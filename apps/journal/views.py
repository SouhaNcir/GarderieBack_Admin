from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers
from django.utils import timezone
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from apps.children.models import Child
from apps.parents.models import Parent
from apps.staff.models import Staff
from .models import (
    DailyJournal, Activity, ActivityPhoto,
    PhotoConsent, ChildPlanNotification
)
from .serializers import (
    DailyJournalSerializer, DailyJournalDetailedSerializer,
    DailyJournalCreateSerializer, ActivitySerializer,
    ActivityDetailedSerializer, ActivityApprovalSerializer,
    ActivityPhotoSerializer, PhotoConsentSerializer,
    PhotoConsentApprovalSerializer, ChildPlanNotificationSerializer,
    ChildPlanNotificationDetailedSerializer,
    BulkActivityApprovalSerializer, NotificationMarkReadSerializer
)


class DailyJournalViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing daily journal entries.
    Admin/Staff can create and manage entries.
    Parents can view entries for their children.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['date', 'created_by']
    ordering_fields = ['date', 'created_at']
    ordering = ['-date']

    def get_queryset(self):
        user = self.request.user
        
        # Admin and staff see all journals
        if hasattr(user, 'staff_profile'):
            return DailyJournal.objects.all()
        
        # Parents only see journals with approved activities for their children
        if hasattr(user, 'parent_profile'):
            parent = user.parent_profile
            children = parent.children.all()
            return DailyJournal.objects.filter(
                activities__child__in=children,
                activities__approved=True
            ).distinct()
        
        return DailyJournal.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DailyJournalDetailedSerializer
        elif self.action == 'create':
            return DailyJournalCreateSerializer
        return DailyJournalSerializer

    def perform_create(self, serializer):
        # Set the current user's staff profile as creator
        try:
            staff = Staff.objects.get(user=self.request.user)
            serializer.save(created_by=staff)
        except Staff.DoesNotExist:
            raise serializers.ValidationError(
                "User must have a staff profile to create journal entries"
            )

    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's journal or create if it doesn't exist"""
        from datetime import date
        today = date.today()
        
        try:
            staff = Staff.objects.get(user=request.user)
        except Staff.DoesNotExist:
            return Response(
                {"error": "User must have a staff profile"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        journal, created = DailyJournal.objects.get_or_create(
            date=today,
            defaults={'created_by': staff}
        )
        
        serializer = self.get_serializer(journal)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_date_range(self, request):
        """Get journals within a date range"""
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        queryset = self.get_queryset()
        
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class ActivityViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing activities.
    Staff can create activities, admin can approve them.
    Parents can view approved activities for their children.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['journal', 'child', 'approved', 'activity_type']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        
        # Admin and staff see all activities
        if hasattr(user, 'staff_profile'):
            return Activity.objects.all()
        
        # Parents only see approved activities for their children
        if hasattr(user, 'parent_profile'):
            parent = user.parent_profile
            children = parent.children.all()
            return Activity.objects.filter(
                child__in=children,
                approved=True
            )
        
        return Activity.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ActivityDetailedSerializer
        elif self.action in ['approve', 'bulk_approve']:
            return ActivityApprovalSerializer
        return ActivitySerializer

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve an activity for parent viewing"""
        activity = self.get_object()
        
        # Only admin/staff can approve
        if not hasattr(request.user, 'staff_profile'):
            return Response(
                {"error": "Only staff can approve activities"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        activity.approved = True
        activity.save()
        
        serializer = self.get_serializer(activity)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def bulk_approve(self, request):
        """Bulk approve multiple activities"""
        if not hasattr(request.user, 'staff_profile'):
            return Response(
                {"error": "Only staff can approve activities"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = BulkActivityApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        activity_ids = serializer.validated_data['activity_ids']
        activities = Activity.objects.filter(id__in=activity_ids)
        activities.update(approved=True)
        
        return Response({
            "count": activities.count(),
            "message": f"{activities.count()} activities approved"
        })

    @action(detail=False, methods=['get'])
    def by_child(self, request):
        """Get activities for a specific child"""
        child_id = request.query_params.get('child_id')
        if not child_id:
            return Response(
                {"error": "child_id parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(child_id=child_id)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_photos(self, request, pk=None):
        """Add photos to an activity"""
        activity = self.get_object()
        
        photos = request.FILES.getlist('photos')
        created_photos = []
        
        for photo in photos:
            activity_photo = ActivityPhoto.objects.create(
                activity=activity,
                photo=photo,
                caption=request.data.get('caption', '')
            )
            created_photos.append(activity_photo)
        
        serializer = ActivityPhotoSerializer(created_photos, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ActivityPhotoViewSet(viewsets.ModelViewSet):
    """ViewSet for managing activity photos"""
    serializer_class = ActivityPhotoSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['activity']

    def get_queryset(self):
        return ActivityPhoto.objects.all()


class PhotoConsentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing photo consent.
    Admin approves photos, parents give consent.
    """
    serializer_class = PhotoConsentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['activity', 'child', 'approved_by_admin', 'parent_consent']

    def get_queryset(self):
        user = self.request.user
        
        # Admin sees all consents
        if hasattr(user, 'staff_profile'):
            return PhotoConsent.objects.all()
        
        # Parents see consents for their children
        if hasattr(user, 'parent_profile'):
            parent = user.parent_profile
            children = parent.children.all()
            return PhotoConsent.objects.filter(child__in=children)
        
        return PhotoConsent.objects.none()

    @action(detail=True, methods=['post'])
    def approve_by_admin(self, request, pk=None):
        """Admin approves photo for visibility to parents"""
        consent = self.get_object()
        
        if not hasattr(request.user, 'staff_profile'):
            return Response(
                {"error": "Only admin can approve photos"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        consent.approved_by_admin = True
        consent.approved_at = timezone.now()
        consent.save()
        
        serializer = self.get_serializer(consent)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def approve_by_parent(self, request, pk=None):
        """Parent gives consent for photo sharing"""
        consent = self.get_object()
        
        # Verify parent owns the child
        if hasattr(request.user, 'parent_profile'):
            parent = request.user.parent_profile
            if consent.child.parent != parent:
                return Response(
                    {"error": "You can only consent to photos of your own children"},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        consent.parent_consent = True
        consent.approved_at = timezone.now()
        consent.save()
        
        serializer = self.get_serializer(consent)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending_admin_approval(self, request):
        """Get photos pending admin approval"""
        queryset = self.get_queryset().filter(approved_by_admin=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending_parent_consent(self, request):
        """Get photos pending parent consent"""
        queryset = self.get_queryset().filter(parent_consent=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class ChildPlanNotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing parent notifications about child's daily plan.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['child', 'parent', 'is_read', 'journal']
    ordering_fields = ['sent_at', 'created_at']
    ordering = ['-sent_at']

    def get_queryset(self):
        user = self.request.user
        
        # Admin sees all notifications
        if hasattr(user, 'staff_profile'):
            return ChildPlanNotification.objects.all()
        
        # Parents see only their own notifications
        if hasattr(user, 'parent_profile'):
            parent = user.parent_profile
            return ChildPlanNotification.objects.filter(parent=parent)
        
        return ChildPlanNotification.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ChildPlanNotificationDetailedSerializer
        return ChildPlanNotificationSerializer

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark notification as read"""
        notification = self.get_object()
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def mark_multiple_as_read(self, request):
        """Mark multiple notifications as read"""
        serializer = NotificationMarkReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        notification_ids = serializer.validated_data['notification_ids']
        notifications = self.get_queryset().filter(id__in=notification_ids)
        
        now = timezone.now()
        notifications.update(is_read=True, read_at=now)
        
        return Response({
            "count": notifications.count(),
            "message": f"{notifications.count()} notifications marked as read"
        })

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread notifications"""
        queryset = self.get_queryset().filter(is_read=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def send_daily_plan(self, request):
        """
        Send notification to parents about their child's daily plan.
        Requires: journal_id, child_id
        """
        journal_id = request.data.get('journal_id')
        child_id = request.data.get('child_id')
        
        if not journal_id or not child_id:
            return Response(
                {"error": "journal_id and child_id are required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            journal = DailyJournal.objects.get(id=journal_id)
            child = Child.objects.get(id=child_id)
            parent = child.parent
        except (DailyJournal.DoesNotExist, Child.DoesNotExist):
            return Response(
                {"error": "Journal or child not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get approved activities for this child in this journal
        activities = Activity.objects.filter(
            journal=journal,
            child=child,
            approved=True
        )
        
        # Create notification
        notification = ChildPlanNotification.objects.create(
            child=child,
            parent=parent,
            journal=journal,
            title=f"Daily Plan for {child.get_full_name()} - {journal.date}",
            message=request.data.get(
                'message',
                f"Here's the daily plan for {child.get_full_name()}"
            )
        )
        
        # Add activities to notification
        notification.activities.set(activities)
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def by_child(self, request):
        """Get notifications for a specific child"""
        child_id = request.query_params.get('child_id')
        if not child_id:
            return Response(
                {"error": "child_id parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(child_id=child_id)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
