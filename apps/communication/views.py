from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Q

from apps.staff.models import Staff
from apps.parents.models import Parent
from apps.children.models import Child
from .models import Message, Announcement, WeeklyEvent, Notification, MessageRecipient
from .serializers import (
    MessageSerializer, MessageDetailedSerializer,
    AnnouncementSerializer, WeeklyEventSerializer,
    NotificationSerializer, MessageRecipientSerializer,
    BulkMessageSerializer, BulkAnnouncementSerializer,
    WeekViewSerializer, QuickStatsSerializer
)


class MessageViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing messages.
    Admin can create and send messages to different audiences.
    Users can view messages sent to them.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['message_type', 'target_group', 'is_pinned', 'is_archived']
    search_fields = ['title', 'content']
    ordering_fields = ['published_at', 'created_at']
    ordering = ['-is_pinned', '-published_at']

    def get_queryset(self):
        user = self.request.user
        
        # Admin/Staff see all messages
        if hasattr(user, 'staff_profile'):
            return Message.objects.all()
        
        # Parents see messages targeted to them or global
        if hasattr(user, 'parent_profile'):
            parent = user.parent_profile
            # Get parent's children's groups
            children = parent.children.all()
            groups = list(children.values_list('group', flat=True).distinct())
            
            return Message.objects.filter(
                Q(message_type='global') |
                Q(message_type='parent', target_parent=parent) |
                Q(message_type='group', target_group__in=groups)
            )
        
        return Message.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MessageDetailedSerializer
        return MessageSerializer

    @action(detail=False, methods=['post'])
    def send_message(self, request):
        """Send a new message to target audience"""
        serializer = BulkMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            staff = Staff.objects.get(user=request.user)
        except Staff.DoesNotExist:
            return Response(
                {"error": "User must have a staff profile"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        message = Message.objects.create(
            title=serializer.validated_data['title'],
            content=serializer.validated_data['content'],
            message_type=serializer.validated_data['message_type'],
            created_by=staff,
            published_at=serializer.validated_data.get('published_at', timezone.now()),
            is_pinned=serializer.validated_data.get('is_pinned', False)
        )
        
        # Handle targeted messages
        if message.message_type == 'parent':
            parent_id = serializer.validated_data.get('target_parent_id')
            if parent_id:
                try:
                    message.target_parent = Parent.objects.get(id=parent_id)
                    message.save()
                except Parent.DoesNotExist:
                    return Response(
                        {"error": "Parent not found"},
                        status=status.HTTP_404_NOT_FOUND
                    )
        elif message.message_type == 'group':
            message.target_group = serializer.validated_data.get('target_group', '')
            message.save()
        
        # Create notifications for recipients
        self._create_notifications_for_message(message)
        
        result_serializer = MessageDetailedSerializer(message)
        return Response(result_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark message as read by current user"""
        message = self.get_object()
        
        try:
            recipient = MessageRecipient.objects.get(
                message=message,
                recipient=request.user
            )
            recipient.mark_as_read()
            return Response({
                "status": "Message marked as read",
                "read_at": recipient.read_at
            })
        except MessageRecipient.DoesNotExist:
            return Response(
                {"error": "You have not received this message"},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['post'])
    def mark_multiple_as_read(self, request):
        """Mark multiple messages as read"""
        message_ids = request.data.get('message_ids', [])
        
        recipients = MessageRecipient.objects.filter(
            message_id__in=message_ids,
            recipient=request.user
        )
        
        count = 0
        for recipient in recipients:
            recipient.mark_as_read()
            count += 1
        
        return Response({
            "count": count,
            "message": f"{count} messages marked as read"
        })

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread messages"""
        try:
            recipient_ids = MessageRecipient.objects.filter(
                recipient=request.user,
                is_read=False
            ).values_list('message_id', flat=True)
            
            messages = self.get_queryset().filter(id__in=recipient_ids)
            serializer = self.get_serializer(messages, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['post'])
    def archive(self, request):
        """Archive a message"""
        message_id = request.data.get('message_id')
        try:
            message = Message.objects.get(id=message_id)
            message.is_archived = True
            message.save()
            return Response({"status": "Message archived"})
        except Message.DoesNotExist:
            return Response(
                {"error": "Message not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def _create_notifications_for_message(self, message):
        """Create notifications based on message type"""
        notification_title = f"New Message: {message.title}"
        
        recipients = []
        if message.message_type == 'global':
            from apps.authentication.models import User
            recipients = User.objects.filter(is_active=True)
        elif message.message_type == 'parent' and message.target_parent:
            if message.target_parent.user:
                recipients = [message.target_parent.user]
        elif message.message_type == 'group':
            children = Child.objects.filter(group=message.target_group)
            parents = Parent.objects.filter(children__in=children).distinct()
            recipients = [p.user for p in parents if p.user]
        elif message.message_type == 'staff':
            staff_members = Staff.objects.filter(is_active=True)
            recipients = [s.user for s in staff_members if s.user]
        
        for user in recipients:
            Notification.objects.create(
                user=user,
                notification_type='message',
                title=notification_title,
                message=message.content[:200],
                related_message=message
            )

    def _create_notifications_for_announcement(self, announcement):
        """Create notifications for announcement"""
        from apps.authentication.models import User
        
        notification_title = f"Announcement: {announcement.title}"
        
        # Send to all active users
        recipients = User.objects.filter(is_active=True)
        
        for user in recipients:
            Notification.objects.create(
                user=user,
                notification_type='announcement',
                title=notification_title,
                message=announcement.content[:200],
                related_announcement=announcement
            )


class AnnouncementViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing announcements.
    Admin can create announcements (closures, events, notices).
    All users can view active announcements.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['announcement_type', 'is_active', 'priority']
    search_fields = ['title', 'content']
    ordering_fields = ['start_date', 'priority', 'created_at']
    ordering = ['-priority', '-start_date']

    def get_queryset(self):
        user = self.request.user
        
        # Staff see all announcements
        if hasattr(user, 'staff_profile'):
            return Announcement.objects.all()
        
        # Parents see active announcements only
        if hasattr(user, 'parent_profile'):
            now = timezone.now()
            return Announcement.objects.filter(
                is_active=True,
                start_date__lte=now
            )
        
        return Announcement.objects.none()

    def get_serializer_class(self):
        return AnnouncementSerializer

    def _create_notifications_for_announcement(self, announcement):
        """Create notifications for announcement"""
        from apps.authentication.models import User
        
        notification_title = f"Announcement: {announcement.title}"
        
        # Send to all active users
        recipients = User.objects.filter(is_active=True)
        
        for user in recipients:
            Notification.objects.create(
                user=user,
                notification_type='announcement',
                title=notification_title,
                message=announcement.content[:200],
                related_announcement=announcement
            )

    def perform_create(self, serializer):
        """Create announcement and generate notifications"""
        announcement = serializer.save()
        self._create_notifications_for_announcement(announcement)

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get currently active announcements"""
        queryset = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def bulk_update(self, request):
        """Perform bulk operations on announcements"""
        serializer = BulkAnnouncementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        announcement_ids = serializer.validated_data['announcement_ids']
        action_type = serializer.validated_data['action']
        
        if action_type == 'activate':
            count = Announcement.objects.filter(id__in=announcement_ids).update(is_active=True)
        elif action_type == 'deactivate':
            count = Announcement.objects.filter(id__in=announcement_ids).update(is_active=False)
        elif action_type == 'delete':
            count, _ = Announcement.objects.filter(id__in=announcement_ids).delete()
        elif action_type == 'prioritize':
            priority = serializer.validated_data.get('priority', 1)
            count = Announcement.objects.filter(id__in=announcement_ids).update(priority=priority)
        else:
            count = 0
        
        return Response({
            "count": count,
            "action": action_type,
            "message": f"{count} announcements updated"
        })

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get announcements filtered by type"""
        ann_type = request.query_params.get('type')
        if not ann_type:
            return Response(
                {"error": "type parameter required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(announcement_type=ann_type)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class WeeklyEventViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing weekly events.
    Admin can create events, parents can view events for their children.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['start_date', 'target_group', 'is_active']
    search_fields = ['title', 'description', 'location']
    ordering_fields = ['start_date', 'start_time', 'created_at']
    ordering = ['start_date', 'start_time']

    def get_queryset(self):
        user = self.request.user
        
        # Staff see all events
        if hasattr(user, 'staff_profile'):
            return WeeklyEvent.objects.all()
        
        # Parents see events for their children's groups
        if hasattr(user, 'parent_profile'):
            parent = user.parent_profile
            children = parent.children.all()
            groups = list(children.values_list('group', flat=True).distinct())
            
            return WeeklyEvent.objects.filter(
                Q(target_group__in=groups) | Q(target_group=''),
                is_active=True
            ).distinct()
        
        return WeeklyEvent.objects.none()

    def get_serializer_class(self):
        return WeeklyEventSerializer

    @action(detail=False, methods=['get'])
    def this_week(self, request):
        """Get events for this week"""
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        
        queryset = self.get_queryset().filter(
            start_date__gte=week_start,
            start_date__lte=week_end
        )
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'week_start': week_start,
            'week_end': week_end,
            'events': serializer.data
        })

    @action(detail=False, methods=['get'])
    def week_view(self, request):
        """Get comprehensive week view with events and announcements"""
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        
        events = self.get_queryset().filter(
            start_date__gte=week_start,
            start_date__lte=week_end
        )
        
        # Get announcements for the week
        announcements = Announcement.objects.filter(
            Q(is_active=True) &
            Q(start_date__lte=week_end) &
            (Q(end_date__isnull=True) | Q(end_date__gte=week_start))
        )
        
        return Response({
            'week_start': week_start,
            'week_end': week_end,
            'events': WeeklyEventSerializer(events, many=True).data,
            'announcements': AnnouncementSerializer(announcements, many=True).data
        })

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming events (next 30 days)"""
        today = timezone.now().date()
        thirty_days_later = today + timedelta(days=30)
        
        queryset = self.get_queryset().filter(
            start_date__gte=today,
            start_date__lte=thirty_days_later
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_group(self, request):
        """Get events for specific group"""
        group = request.query_params.get('group')
        if not group:
            return Response(
                {"error": "group parameter required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(
            Q(target_group=group) | Q(target_group='')
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notifications.
    Users can view their own notifications.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['notification_type', 'is_read']
    ordering_fields = ['created_at']
    ordering = ['-is_read', '-created_at']

    def get_queryset(self):
        # Users only see their own notifications
        return Notification.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return NotificationSerializer
        return NotificationSerializer

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark a notification as read"""
        notification = self.get_object()
        notification.mark_as_read()
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Mark all unread notifications as read"""
        notifications = self.get_queryset().filter(is_read=False)
        count = notifications.count()
        
        for notif in notifications:
            notif.mark_as_read()
        
        return Response({
            "count": count,
            "message": f"{count} notifications marked as read"
        })

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread notifications"""
        queryset = self.get_queryset().filter(is_read=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({"unread_count": count})

    @action(detail=False, methods=['delete'])
    def clear_all(self, request):
        """Delete all notifications for user"""
        count, _ = self.get_queryset().delete()
        return Response({
            "count": count,
            "message": f"{count} notifications deleted"
        })

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get notifications filtered by type"""
        notif_type = request.query_params.get('type')
        if not notif_type:
            return Response(
                {"error": "type parameter required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(notification_type=notif_type)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CommunicationDashboardViewSet(viewsets.ViewSet):
    """Dashboard endpoint for communication statistics"""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get communication statistics"""
        user = request.user
        
        total_messages = Message.objects.count()
        unread_messages = MessageRecipient.objects.filter(
            recipient=user,
            is_read=False
        ).count()
        
        active_announcements = Announcement.objects.filter(
            is_active=True,
            start_date__lte=timezone.now()
        ).count()
        
        upcoming_events = WeeklyEvent.objects.filter(
            is_active=True,
            start_date__gte=timezone.now().date()
        ).count()
        
        unread_notifications = Notification.objects.filter(
            user=user,
            is_read=False
        ).count()
        
        return Response({
            'total_messages': total_messages,
            'unread_messages': unread_messages,
            'active_announcements': active_announcements,
            'upcoming_events': upcoming_events,
            'unread_notifications': unread_notifications
        })

