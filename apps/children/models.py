from django.db import models
from apps.parents.models import Parent
from apps.staff.models import Staff


class Child(models.Model):
    class GenderChoices(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'

    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    birth_date = models.DateField()
    gender = models.CharField(max_length=1, choices=GenderChoices.choices)
    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE,
        related_name='children'
    )
    educator = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_children'
    )
    group = models.CharField(max_length=50, blank=True)
    registration_date = models.DateField(auto_now_add=True)

    # Health & safety fields
    has_allergies = models.BooleanField(default=False)
    chronic_conditions = models.TextField(blank=True)
    
    class AllergyTriggerChoices(models.TextChoices):
        PEANUTS = 'peanuts', 'Peanuts / Tree Nuts'
        MILK = 'milk', 'Milk'
        EGGS = 'eggs', 'Eggs'
        GLUTEN = 'gluten', 'Gluten'
        POLLEN = 'pollen', 'Pollen'
        DUST = 'dust', 'Dust'
        SEAFOOD = 'seafood', 'Seafood'
        OTHER = 'other', 'Other'

    class AllergySeverityChoices(models.TextChoices):
        MILD = 'mild', 'Mild'
        MODERATE = 'moderate', 'Moderate'
        SEVERE = 'severe', 'Severe / Anaphylaxis'

    class DietaryPreferenceChoices(models.TextChoices):
        NO_RESTRICTION = 'no_restriction', 'No restrictions'
        VEGETARIAN = 'vegetarian', 'Vegetarian'
        HALAL_KOSHER = 'halal_kosher', 'Halal / Kosher'
        OTHER = 'other', 'Other'

    # Dietary
    dietary_preference = models.CharField(
        max_length=30,
        choices=DietaryPreferenceChoices.choices,
        default=DietaryPreferenceChoices.NO_RESTRICTION
    )
    dietary_instructions = models.TextField(blank=True)

    # Emergency contacts stored per-child
    # Emergency contacts stored per-child
    # List of {full_name, role, phone, notes}
    class EmergencyContactRoleChoices(models.TextChoices):
        MOTHER = 'Mother', 'Mother'
        FATHER = 'Father', 'Father'
        GUARDIAN = 'Guardian', 'Guardian'
        PEDIATRICIAN = 'Pediatrician', 'Pediatrician'
        OTHER = 'Other', 'Other'

    emergency_contacts = models.JSONField(default=list, blank=True)

    # Group relation (new) - to be used as selectable groups
    # Note: keep existing `group` CharField for backward compatibility; new relation is `group_ref`.
    # Frontend should prefer `group_ref` (id) for selects.
    group_ref = models.ForeignKey(
        'Group', on_delete=models.SET_NULL, null=True, blank=True, related_name='children'
    )

    # Documents
    birth_certificate = models.FileField(
        upload_to='children/documents/birth_certificates/',
        null=True,
        blank=True
    )
    vaccination_record = models.FileField(
        upload_to='children/documents/vaccination_records/',
        null=True,
        blank=True
    )
    health_insurance_document = models.FileField(
        upload_to='children/documents/insurance/',
        null=True,
        blank=True
    )

    # Pediatrician stored per-child (no global model)
    pediatrician_name = models.CharField(max_length=150, blank=True)
    pediatrician_clinic = models.CharField(max_length=150, blank=True)
    pediatrician_phone = models.CharField(max_length=50, blank=True)

    # Per-child structured medical data (stored as JSON)
    # allergies: list of {trigger, other_trigger?, severity, reaction_symptoms, emergency_action_plan}
    # medications: list of {name, dosage, frequency}
    allergies = models.JSONField(default=list, blank=True)
    medications = models.JSONField(default=list, blank=True)

    medical_notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    photo = models.ImageField(
        upload_to='enfants/',
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'children'
        ordering = ['last_name', 'first_name']
        verbose_name = 'Child'
        verbose_name_plural = 'Children'

    def __str__(self):
        return f"{self.get_full_name()}"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        years = today.year - self.birth_date.year
        if today.month < self.birth_date.month or (
            today.month == self.birth_date.month and today.day < self.birth_date.day
        ):
            years -= 1
        return years


class Group(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'groups'
        verbose_name = 'Group'
        verbose_name_plural = 'Groups'

    def __str__(self):
        return self.name
