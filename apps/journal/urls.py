from rest_framework.routers import DefaultRouter
from .views import (
    DailyJournalViewSet, ActivityViewSet, ActivityPhotoViewSet,
    PhotoConsentViewSet, ChildPlanNotificationViewSet
)

router = DefaultRouter()
router.register('daily-journals', DailyJournalViewSet, basename='daily-journals')
router.register('activities', ActivityViewSet, basename='activities')
router.register('activity-photos', ActivityPhotoViewSet, basename='activity-photos')
router.register('photo-consents', PhotoConsentViewSet, basename='photo-consents')
router.register('child-plan-notifications', ChildPlanNotificationViewSet, basename='child-plan-notifications')

urlpatterns = router.urls

