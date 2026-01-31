from rest_framework.routers import DefaultRouter
from .views import (
    MessageViewSet, AnnouncementViewSet, WeeklyEventViewSet,
    NotificationViewSet, CommunicationDashboardViewSet
)

router = DefaultRouter()
router.register('messages', MessageViewSet, basename='messages')
router.register('announcements', AnnouncementViewSet, basename='announcements')
router.register('events', WeeklyEventViewSet, basename='events')
router.register('notifications', NotificationViewSet, basename='notifications')
router.register('dashboard', CommunicationDashboardViewSet, basename='dashboard')

urlpatterns = router.urls
