from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ChildAttendanceViewSet, StaffAttendanceViewSet

router = DefaultRouter()
router.register(r'children', ChildAttendanceViewSet, basename='child-attendance')
router.register(r'staff', StaffAttendanceViewSet, basename='staff-attendance')

urlpatterns = [
    path('', include(router.urls)),
]
