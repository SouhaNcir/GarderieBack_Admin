from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Parent
from .serializers import ParentSerializer, ParentDetailSerializer
from core.permissions import IsDirectorOrAdmin


class ParentViewSet(viewsets.ModelViewSet):
    queryset = Parent.objects.all()
    serializer_class = ParentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['last_name', 'first_name', 'email', 'phone_number']
    ordering_fields = ['last_name', 'first_name', 'created_at']
    ordering = ['last_name', 'first_name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ParentDetailSerializer
        return ParentSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsDirectorOrAdmin()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def active(self, request):
        active_parents = self.queryset.filter(is_active=True)
        serializer = self.get_serializer(active_parents, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def children(self, request, pk=None):
        parent = self.get_object()
        from apps.children.serializers import ChildSerializer
        children = parent.children.all()
        serializer = ChildSerializer(children, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        total_parents = self.queryset.count()
        active_parents = self.queryset.filter(is_active=True).count()

        return Response({
            'total_parents': total_parents,
            'active_parents': active_parents,
            'inactive_parents': total_parents - active_parents,
        })
