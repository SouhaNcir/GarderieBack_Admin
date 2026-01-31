from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    from apps.children.models import Child
    from apps.parents.models import Parent
    from apps.staff.models import Staff
    from apps.authentication.models import UserProfile

    total_children = Child.objects.count()
    active_children = Child.objects.filter(is_active=True).count()

    total_parents = Parent.objects.count()
    active_parents = Parent.objects.filter(is_active=True).count()

    total_staff = Staff.objects.count()
    active_staff = Staff.objects.filter(is_active=True).count()
    educators = Staff.objects.filter(role='educator', is_active=True).count()

    # Gender distribution
    male_children = Child.objects.filter(gender='M').count()
    female_children = Child.objects.filter(gender='F').count()

    # Children by group
    from django.db.models import Count
    groups = Child.objects.values('group').annotate(
        count=Count('id')
    ).order_by('group')

    # Recent registrations (last 30 days)
    from django.utils import timezone
    from datetime import timedelta
    thirty_days_ago = timezone.now().date() - timedelta(days=30)
    recent_registrations = Child.objects.filter(
        registration_date__gte=thirty_days_ago
    ).count()

    return Response({
        'children': {
            'total': total_children,
            'active': active_children,
            'inactive': total_children - active_children,
            'male': male_children,
            'female': female_children,
            'recent_registrations': recent_registrations,
            'by_group': list(groups),
        },
        'parents': {
            'total': total_parents,
            'active': active_parents,
            'inactive': total_parents - active_parents,
        },
        'staff': {
            'total': total_staff,
            'active': active_staff,
            'inactive': total_staff - active_staff,
            'educators': educators,
        },
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_role_info(request):
    from apps.authentication.models import UserProfile

    user = request.user
    role = None
    if hasattr(user, 'profile'):
        role = user.profile.role
        role_display = user.profile.get_role_display()
    else:
        role_display = 'No Profile'

    return Response({
        'user_id': user.id,
        'email': user.email,
        'full_name': user.get_full_name(),
        'role': role,
        'role_display': role_display,
        'is_superuser': user.is_superuser,
    })
