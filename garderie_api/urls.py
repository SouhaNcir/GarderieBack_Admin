from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/children/', include('apps.children.urls')),
    path('api/parents/', include('apps.parents.urls')),
    path('api/staff/', include('apps.staff.urls')),
    path('api/dashboard/', include('apps.dashboard.urls')),
    path('api/journal/', include('apps.journal.urls')),
    path('api/communication/', include('apps.communication.urls')),
    path('api/financial/', include('apps.financial.urls')),
    path('api/events/', include('apps.events.urls')),
    path('api/attendance/', include('apps.attendance.urls')),
    path('api/payments/', include('apps.payment.urls')),
    path('api/invoices/', include('apps.invoice.urls')),
    path('api/planning/', include('apps.planning.urls')),
    path('api/rooms/', include('apps.rooms.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

