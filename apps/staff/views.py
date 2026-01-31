from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Staff
from .serializers import StaffSerializer, StaffDetailSerializer, StaffCreateSerializer
from core.permissions import IsDirectorOrAdmin


class StaffViewSet(viewsets.ModelViewSet):
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'is_active']
    search_fields = ['last_name', 'first_name', 'email', 'phone_number']
    ordering_fields = ['last_name', 'first_name', 'hire_date']
    ordering = ['last_name', 'first_name']

    def get_serializer_class(self):
        if self.action == 'create':
            return StaffCreateSerializer
        if self.action == 'retrieve':
            return StaffDetailSerializer
        return StaffSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsDirectorOrAdmin()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def active(self, request):
        active_staff = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(active_staff, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def educators(self, request):
        educators = self.queryset.filter(role='educator', is_active=True)
        serializer = self.get_serializer(educators, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def children(self, request, pk=None):
        staff = self.get_object()
        from apps.children.serializers import ChildSerializer
        children = staff.assigned_children.filter(is_active=True)
        serializer = ChildSerializer(children, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        total_staff = self.queryset.count()
        active_staff = self.queryset.filter(is_active=True).count()
        educators = self.queryset.filter(role='educator', is_active=True).count()
        assistants = self.queryset.filter(role='assistant', is_active=True).count()
        directors = self.queryset.filter(role='director', is_active=True).count()

        return Response({
            'total_staff': total_staff,
            'active_staff': active_staff,
            'inactive_staff': total_staff - active_staff,
            'educators': educators,
            'assistants': assistants,
            'directors': directors,
        })
