from rest_framework import viewsets, permissions
from .models import Assignment
from .serializers import AssignmentSerializer


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["day", "staff", "room", "group", "role"]
    search_fields = ["room", "group", "staff__first_name", "staff__last_name"]
    ordering_fields = ["day", "start", "end", "created_at"]
    ordering = ["day", "start"]
