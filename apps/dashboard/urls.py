from django.urls import path
from .views import dashboard_stats, user_role_info

urlpatterns = [
    path('stats/', dashboard_stats, name='dashboard-stats'),
    path('user-info/', user_role_info, name='user-info'),
]
