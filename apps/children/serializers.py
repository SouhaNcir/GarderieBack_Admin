from rest_framework import serializers
from .models import Child
from apps.parents.serializers import ParentSerializer
from apps.staff.serializers import StaffSerializer


class ChildSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    age = serializers.ReadOnlyField()
    parent_name = serializers.SerializerMethodField()
    educator_name = serializers.SerializerMethodField()
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    parent_phone = serializers.SerializerMethodField()

    class Meta:
        model = Child
        fields = [
            'id', 'last_name', 'first_name', 'full_name', 'age',
            'birth_date', 'gender', 'gender_display',
            'parent', 'parent_name', 'parent_phone', 'educator', 'educator_name',
            'group', 'group_ref', 'registration_date',
            'has_allergies', 'allergies',
            'dietary_preference', 'dietary_instructions',
            'chronic_conditions', 'medical_notes',
            'birth_certificate', 'vaccination_record', 'health_insurance_document',
            'pediatrician_name', 'pediatrician_clinic', 'pediatrician_phone',
            'medications',
            'emergency_contacts',
            'is_active', 'created_at', 'updated_at', 'photo'
        ]
        read_only_fields = ['id', 'registration_date', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_parent_name(self, obj):
        return obj.parent.get_full_name() if obj.parent else None

    def get_parent_phone(self, obj):
        return obj.parent.phone_number if obj.parent else None

    def get_educator_name(self, obj):
        return obj.educator.get_full_name() if obj.educator else None



class ChildCreateUpdateSerializer(serializers.ModelSerializer):
    # expect allergies as list of dicts and medications as list of dicts
    allergies = serializers.ListField(child=serializers.DictField(), required=False)
    medications = serializers.ListField(child=serializers.DictField(), required=False)
    emergency_contacts = serializers.ListField(child=serializers.DictField(), required=False)

    class Meta:
        model = Child
        fields = [
            'last_name', 'first_name', 'birth_date', 'gender',
            'parent', 'educator', 'group',
            'has_allergies', 'allergies', 'chronic_conditions', 'medical_notes',
            'birth_certificate', 'vaccination_record', 'health_insurance_document',
            'pediatrician_name', 'pediatrician_clinic', 'pediatrician_phone',
            'medications', 'dietary_preference', 'dietary_instructions',
            'emergency_contacts', 'is_active', 'group_ref'
        ]

    def to_internal_value(self, data):
        # Si les champs arrivent sous forme de chaînes JSON (multipart), les convertir avant validation ListField
        import json
        mutable = data.copy()
        for key in ['allergies', 'emergency_contacts', 'medications']:
            val = mutable.get(key)
            if isinstance(val, str):
                try:
                    loaded = json.loads(val)
                    # Si la valeur est doublement nestée [[...]], aplatir d'un niveau
                    if isinstance(loaded, list) and len(loaded) == 1 and isinstance(loaded[0], list):
                        loaded = loaded[0]
                    mutable[key] = loaded
                except json.JSONDecodeError:
                    # Laisser la validation standard gérer l'erreur de format
                    pass
            elif isinstance(val, list) and len(val) == 1 and isinstance(val[0], list):
                # Cas où DRF a déjà créé une liste contenant une liste
                mutable[key] = val[0]
        return super().to_internal_value(mutable)

    def validate(self, data):
        allergies = data.get('allergies', []) or []
        contacts = data.get('emergency_contacts', []) or []

        has_allergies = data.get('has_allergies')
        if has_allergies and (not allergies or len(allergies) == 0):
            raise serializers.ValidationError({'allergies': 'has_allergies is true but no allergy entries were provided.'})
        # Validate structured allergies
        from .models import Child
        triggers = {c.value for c in Child.AllergyTriggerChoices}
        severities = {s.value for s in Child.AllergySeverityChoices}
        for idx, a in enumerate(allergies):
            if not isinstance(a, dict):
                raise serializers.ValidationError({f'allergies[{idx}]': 'Each allergy entry must be an object.'})
            trigger = a.get('trigger')
            if not trigger:
                raise serializers.ValidationError({f'allergies[{idx}].trigger': 'This field is required.'})
            if trigger not in triggers:
                raise serializers.ValidationError({f'allergies[{idx}].trigger': 'Invalid trigger.'})
            if trigger == Child.AllergyTriggerChoices.OTHER and not a.get('other_trigger'):
                raise serializers.ValidationError({f'allergies[{idx}].other_trigger': 'Provide other_trigger when trigger is Other.'})
            severity = a.get('severity')
            if not severity or severity not in severities:
                raise serializers.ValidationError({f'allergies[{idx}].severity': 'Invalid or missing severity.'})
            # reaction symptoms and emergency action plan should be provided
            if not a.get('reaction_symptoms'):
                raise serializers.ValidationError({f'allergies[{idx}].reaction_symptoms': 'Reaction symptoms are required.'})
            if not a.get('emergency_action_plan'):
                raise serializers.ValidationError({f'allergies[{idx}].emergency_action_plan': 'Emergency action plan is required.'})

        # Validate emergency contacts
        from .models import Child
        valid_roles = {r.value for r in Child.EmergencyContactRoleChoices}
        for idx, c in enumerate(contacts):
            if not isinstance(c, dict):
                raise serializers.ValidationError({f'emergency_contacts[{idx}]': 'Each contact must be an object.'})
            if not c.get('full_name'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].full_name': 'Full name is required.'})
            if not c.get('role') or c.get('role') not in valid_roles:
                raise serializers.ValidationError({f'emergency_contacts[{idx}].role': f'Role is required and must be one of {sorted(valid_roles)}.'})
            if not c.get('phone'):
                raise serializers.ValidationError({f'emergency_contacts[{idx}].phone': 'Phone is required.'})
        return data


# Backwards-compatible names used by views
class ChildDetailSerializer(ChildSerializer):
    parent = ParentSerializer(read_only=True)
    educator = StaffSerializer(read_only=True)

    class Meta(ChildSerializer.Meta):
        fields = ChildSerializer.Meta.fields


ChildCreateSerializer = ChildCreateUpdateSerializer
