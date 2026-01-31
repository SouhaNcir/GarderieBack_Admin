from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .models import Child
from .serializers import (
    ChildSerializer,
    ChildDetailSerializer,
    ChildCreateSerializer,
)
from core.permissions import IsDirectorOrAdmin, IsEducatorOrDirector





def is_parent(user):
    return hasattr(user, 'profile') and user.profile.role == 'parent'


class ChildViewSet(viewsets.ModelViewSet):
    queryset = Child.objects.select_related('parent', 'educator').all()
    serializer_class = ChildSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['gender', 'group', 'is_active', 'parent', 'educator']
    search_fields = ['last_name', 'first_name']
    ordering_fields = ['last_name', 'first_name', 'birth_date', 'registration_date']
    ordering = ['last_name', 'first_name']
    # Autoriser JSON pour envoyer les listes/dicts (allergies, emergency_contacts)
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        if is_parent(user):
            try:
                parent = user.parent_profile
                queryset = queryset.filter(parent=parent)
            except Exception:
                pass

        return queryset

    def get_serializer_class(self):
        if self.action == 'create':
            return ChildCreateSerializer
        if self.action == 'retrieve':
            return ChildDetailSerializer
        return ChildSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsDirectorOrAdmin()]
        if self.action in ['create', 'list']:
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        child = serializer.save()
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        child = serializer.save()
        return Response(self.get_serializer(child).data)

    @action(detail=False, methods=['get'])
    def active(self, request):
        active_children = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(active_children, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_group(self, request):
        group = request.query_params.get('group')
        if not group:
            return Response({'error': 'Group parameter is required'}, status=status.HTTP_400_BAD_REQUEST)

        children = self.get_queryset().filter(group=group, is_active=True)
        serializer = self.get_serializer(children, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_educator(self, request):
        educator_id = request.query_params.get('educator_id')
        if not educator_id:
            return Response({'error': 'Educator ID parameter is required'}, status=status.HTTP_400_BAD_REQUEST)

        children = self.get_queryset().filter(educator_id=educator_id, is_active=True)
        serializer = self.get_serializer(children, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def medical_info(self, request, pk=None):
        child = self.get_object()
        data = {
            'id': child.id,
            'full_name': child.get_full_name(),
            'has_allergies': child.has_allergies,
            'allergies': child.allergies,
            'medications': child.medications,
            'chronic_conditions': child.chronic_conditions,
            'medical_notes': child.medical_notes,
            'birth_date': child.birth_date,
            'gender': child.get_gender_display(),
            'pediatrician': {
                'name': child.pediatrician_name,
                'clinic': child.pediatrician_clinic,
                'phone': child.pediatrician_phone,
            },
            'birth_certificate': child.birth_certificate.url if child.birth_certificate else None,
            'vaccination_record': child.vaccination_record.url if child.vaccination_record else None,
            'health_insurance_document': child.health_insurance_document.url if child.health_insurance_document else None,
        }
        return Response(data)

    @action(detail=False, methods=['get'], url_path='health-meta')
    def health_meta(self, request):
        # Return choice lists for allergy triggers, severities, dietary options and contact roles
        triggers = [{'value': c.value, 'label': c.label} for c in Child.AllergyTriggerChoices]
        severities = [{'value': c.value, 'label': c.label} for c in Child.AllergySeverityChoices]
        dietary = [{'value': c.value, 'label': c.label} for c in Child.DietaryPreferenceChoices]
        contact_roles = [{'value': c.value, 'label': c.label} for c in Child.EmergencyContactRoleChoices]
        # include groups and list of children per group (id + name)
        from .models import Group
        groups = []
        for g in Group.objects.all():
            children = [{'id': c.id, 'full_name': c.get_full_name()} for c in g.children.filter(is_active=True)]
            groups.append({'id': g.id, 'name': g.name, 'children': children})
        return Response({'allergy_triggers': triggers, 'allergy_severities': severities, 'dietary_preferences': dietary, 'contact_roles': contact_roles, 'groups': groups})

    @action(detail=False, methods=['get'])
    def stats(self, request):
        from django.db.models import Count, Q

        queryset = self.get_queryset()
        if is_parent(request.user):
            queryset = self.queryset

        total_children = queryset.count()
        active_children = queryset.filter(is_active=True).count()
        male_children = queryset.filter(gender='M').count()
        female_children = queryset.filter(gender='F').count()

        groups = queryset.values('group').annotate(
            count=Count('id')
        ).order_by('group')

        return Response({
            'total_children': total_children,
            'active_children': active_children,
            'inactive_children': total_children - active_children,
            'male_children': male_children,
            'female_children': female_children,
            'by_group': list(groups),
        })
