from decimal import Decimal
import json
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Staff
from apps.children.models import Group

User = get_user_model()


class StaffSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    assigned_children_count = serializers.SerializerMethodField()
    groups = serializers.SerializerMethodField()
    default_group = serializers.SerializerMethodField()

    class Meta:
        model = Staff
        fields = [
            'id', 'user', 'last_name', 'first_name', 'full_name',
            'role', 'role_display', 'phone_number', 'email',
            'street_address', 'city', 'state', 'postal_code',
            'cin_card', 'passport_number', 'cv', 'certificate', 'diploma',
            'groups', 'default_group', 'monthly_salary', 'emergency_contacts',
            'hire_date', 'is_active', 'assigned_children_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'assigned_children_count']

    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_assigned_children_count(self, obj):
        try:
            return obj.assigned_children.filter(is_active=True).count()
        except:
            return 0
    
    def get_default_group(self, obj):
        """Retourne le nom du premier groupe assigné à cet éducateur"""
        first_group = obj.groups.first()
        return first_group.name if first_group else ""
    
    def get_groups(self, obj):
        from apps.children.models import Child
        from django.db import models as django_models
        groups_data = []
        for g in obj.groups.all():
            # Récupérer les enfants de ce groupe via group_ref ou group (CharField)
            children = Child.objects.filter(
                django_models.Q(group_ref=g) | django_models.Q(group=g.name),
                is_active=True
            ).values('id', 'first_name', 'last_name', 'birth_date')
            
            groups_data.append({
                'id': g.id,
                'name': g.name,
                'children': list(children)
            })
        return groups_data


class StaffDetailSerializer(StaffSerializer):
    assigned_children = serializers.SerializerMethodField()

    class Meta(StaffSerializer.Meta):
        fields = StaffSerializer.Meta.fields + ['assigned_children']

    def get_assigned_children(self, obj):
        from apps.children.serializers import ChildSerializer
        try:
            children = obj.assigned_children.filter(is_active=True)
            return ChildSerializer(children, many=True).data
        except:
            return []

    def get_groups(self, obj):
        from apps.children.models import Child
        from django.db import models as django_models
        groups_data = []
        for g in obj.groups.all():
            # Récupérer les enfants de ce groupe via group_ref ou group (CharField)
            children = Child.objects.filter(
                django_models.Q(group_ref=g) | django_models.Q(group=g.name),
                is_active=True
            ).values('id', 'first_name', 'last_name', 'birth_date')
            
            groups_data.append({
                'id': g.id,
                'name': g.name,
                'children': list(children)
            })
        return groups_data


class StaffCreateSerializer(serializers.ModelSerializer):
    # Allow creating linked User with username and password
    username = serializers.CharField(write_only=True, required=False)
    password = serializers.CharField(write_only=True, required=False)
    generated_password = serializers.SerializerMethodField(read_only=True)
    # Alias to accept a single group name/id from the UI without raising "field not allowed"
    group = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Staff
        fields = [
            'last_name', 'first_name', 'role', 'phone_number',
            'email', 'street_address', 'city', 'state', 'postal_code',
            'cin_card', 'passport_number', 'cv', 'certificate', 'diploma',
            'groups', 'group', 'monthly_salary', 'emergency_contacts',
            'hire_date', 'is_active', 'username', 'password', 'generated_password'
        ]

    def _resolve_groups_from_payload(self, validated_groups=None):
        """Accept both group ids and group names coming from the UI.

        Front currently sends `group` as a single value (name) instead of
        `groups` (list of ids). This helper normalizes both cases so that
        staff are actually linked to children groups.
        """
        resolved = []

        # 1) Already-validated ids (if the request used the correct `groups` field)
        if validated_groups:
            resolved.extend(Group.objects.filter(id__in=validated_groups))

        # 2) Raw payload coming as `group` or `groups` (string, list, or JSON string)
        raw = self.initial_data.get('group') if hasattr(self, 'initial_data') else None
        if raw in [None, '']:
            raw = self.initial_data.get('groups') if hasattr(self, 'initial_data') else None

        if raw not in [None, '']:
            candidates = raw
            if isinstance(raw, str):
                try:
                    candidates = json.loads(raw)
                except json.JSONDecodeError:
                    # allow comma-separated values or a single name
                    if ',' in raw:
                        candidates = [part.strip() for part in raw.split(',') if part.strip()]
                    else:
                        candidates = [raw]

            if not isinstance(candidates, (list, tuple)):
                candidates = [candidates]

            for value in candidates:
                # Support dict values {id: ..} or {name: ..}
                if isinstance(value, dict):
                    value = value.get('id') or value.get('value') or value.get('name')

                if isinstance(value, str) and value.isdigit():
                    value = int(value)

                if isinstance(value, int):
                    try:
                        resolved.append(Group.objects.get(id=value))
                    except Group.DoesNotExist:
                        continue
                elif isinstance(value, str):
                    group_obj, _ = Group.objects.get_or_create(name=value)
                    resolved.append(group_obj)

        # Remove duplicates while preserving order
        seen = set()
        unique_resolved = []
        for g in resolved:
            if g.id not in seen:
                seen.add(g.id)
                unique_resolved.append(g)
        return unique_resolved

    def create(self, validated_data):
        username = validated_data.pop('username', None)
        password = validated_data.pop('password', None)
        email = validated_data.get('email')
        user = None
        if username:
            if password:
                user = User.objects.create_user(username=username, password=password, email=email)
            else:
                # if username exists, treat as selecting existing user; otherwise create with generated password
                try:
                    user = User.objects.get(username=username)
                except User.DoesNotExist:
                    import secrets
                    generated = secrets.token_urlsafe(8)
                    user = User.objects.create_user(username=username, password=generated, email=email)
                    # attach generated password to be returned in response
                    validated_data['_generated_password'] = generated
        groups = validated_data.pop('groups', None)
        # Remove single group alias to avoid unexpected kwarg to model
        single_group = validated_data.pop('group', None)

        try:
            staff = Staff.objects.create(user=user, **validated_data)
        except Exception as exc:
            # Catch IntegrityError (e.g., duplicate email) and re-raise as ValidationError
            from django.db import IntegrityError
            if isinstance(exc, IntegrityError):
                raise serializers.ValidationError({'email': 'Cet email est déjà utilisé.'})
            raise

        resolved_groups = self._resolve_groups_from_payload(groups)
        if single_group:
            # ensure single alias also flows into resolver
            if not resolved_groups:
                resolved_groups = []
            # single_group is already a string, so process it directly
            if isinstance(single_group, str) and single_group.strip():
                group_obj, _ = Group.objects.get_or_create(name=single_group.strip())
                if group_obj not in resolved_groups:
                    resolved_groups.append(group_obj)
        if resolved_groups:
            staff.groups.set(resolved_groups)
        # if we generated a password, attach it to the instance for the serializer method
        if validated_data.get('_generated_password'):
            staff._generated_password = validated_data.get('_generated_password')
        return staff

    def update(self, instance, validated_data):
        # handle user creation/update
        username = validated_data.pop('username', None)
        password = validated_data.pop('password', None)
        if username and password:
            if instance.user:
                instance.user.username = username
                if password:
                    instance.user.set_password(password)
                instance.user.email = validated_data.get('email', instance.user.email)
                instance.user.save()
            else:
                user = User.objects.create_user(username=username, password=password, email=validated_data.get('email'))
                instance.user = user
        elif username and not password:
            # username provided without password: if user exists attach it, otherwise create and generate password
            try:
                user = User.objects.get(username=username)
                instance.user = user
            except User.DoesNotExist:
                import secrets
                generated = secrets.token_urlsafe(8)
                user = User.objects.create_user(username=username, password=generated, email=validated_data.get('email'))
                instance.user = user
                instance._generated_password = generated
        groups = validated_data.pop('groups', None)
        single_group = validated_data.pop('group', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        resolved_groups = self._resolve_groups_from_payload(groups)
        if single_group:
            if not resolved_groups:
                resolved_groups = []
            # single_group is already a string, so process it directly
            if isinstance(single_group, str) and single_group.strip():
                group_obj, _ = Group.objects.get_or_create(name=single_group.strip())
                if group_obj not in resolved_groups:
                    resolved_groups.append(group_obj)
        if resolved_groups:
            instance.groups.set(resolved_groups)
        instance.save()
        return instance

    def get_generated_password(self, obj):
        return getattr(obj, '_generated_password', None)

    def validate(self, data):
        # Pré-valider l'unicité du username pour éviter une IntegrityError 500
        username = data.get('username')
        if username:
            qs = User.objects.filter(username=username)
            if self.instance and self.instance.user:
                qs = qs.exclude(id=self.instance.user.id)
            if qs.exists():
                raise serializers.ValidationError({'username': 'Ce nom d\'utilisateur existe déjà.'})

        # Pré-valider l'unicité de l'email sur le modèle User (email unique)
        email = data.get('email')
        if email:
            qs = User.objects.filter(email=email)
            if self.instance and self.instance.user:
                qs = qs.exclude(id=self.instance.user.id)
            if qs.exists():
                raise serializers.ValidationError({'email': 'Cet email est déjà utilisé.'})

        contacts = data.get('emergency_contacts', [])
        for idx, c in enumerate(contacts):
            if not isinstance(c, dict):
                raise serializers.ValidationError({f'emergency_contacts[{idx}]': 'Each contact must be an object.'})
            if not c.get('full_name'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].full_name': 'Full name is required.'})
            if not c.get('phone'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].phone': 'Phone is required.'})
            if not c.get('role'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].role': 'Role is required.'})
        return data
