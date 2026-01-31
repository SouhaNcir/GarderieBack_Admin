from rest_framework import serializers
from .models import Parent


class ParentSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    children_count = serializers.SerializerMethodField()

    class Meta:
        model = Parent
        fields = [
            'id', 'user', 'last_name', 'first_name', 'full_name',
            'phone_number', 'email', 'address', 'emergency_contact',
            'emergency_phone', 'emergency_contacts', 'is_active', 'children_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'children_count']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_children_count(self, obj):
        return obj.children.count()


class ParentDetailSerializer(ParentSerializer):
    children = serializers.SerializerMethodField()

    class Meta(ParentSerializer.Meta):
        fields = ParentSerializer.Meta.fields + ['children']

    def get_children(self, obj):
        from apps.children.serializers import ChildSerializer
        return ChildSerializer(obj.children.all(), many=True).data


class ParentCreateSerializer(serializers.ModelSerializer):
    # accept structured emergency contacts and nested children creation
    emergency_contacts = serializers.ListField(child=serializers.DictField(), required=False)
    children = serializers.ListField(child=serializers.DictField(), required=False)

    class Meta:
        model = Parent
        fields = ['user', 'last_name', 'first_name', 'phone_number', 'email', 'address', 'emergency_contacts', 'children', 'is_active']

    def validate(self, data):
        # validate emergency contacts
        contacts = data.get('emergency_contacts', [])
        from apps.children.models import Child as ChildModel
        valid_roles = {r.value for r in ChildModel.EmergencyContactRoleChoices}
        for idx, c in enumerate(contacts):
            if not isinstance(c, dict):
                raise serializers.ValidationError({f'emergency_contacts[{idx}]': 'Each contact must be an object.'})
            if not c.get('full_name'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].full_name': 'Full name is required.'})
            if not c.get('phone'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].phone': 'Phone is required.'})
            if not c.get('role') or c.get('role') not in valid_roles:
                raise serializers.ValidationError({f'emergency_contacts[{idx}].role': f'Role is required and must be one of {sorted(valid_roles)}.'})

        # children nested creation validation (ensure minimal fields)
        children = data.get('children', [])
        for idx, ch in enumerate(children):
            if not isinstance(ch, dict):
                raise serializers.ValidationError({f'children[{idx}]': 'Each child must be an object.'})
            if not ch.get('last_name') or not ch.get('first_name') or not ch.get('birth_date') or not ch.get('gender'):
                raise serializers.ValidationError({f'children[{idx}]': 'Child must include last_name, first_name, birth_date, and gender.'})

        return data

    def create(self, validated_data):
        children_data = validated_data.pop('children', [])
        emergency_contacts = validated_data.get('emergency_contacts', [])
        parent = Parent.objects.create(**validated_data)
        # set emergency_contacts if provided
        if emergency_contacts:
            parent.emergency_contacts = emergency_contacts
            parent.save()

        # create children and link to parent
        from apps.children.models import Child
        for ch in children_data:
            ch.pop('id', None)
            Child.objects.create(parent=parent, **ch)

        return parent
