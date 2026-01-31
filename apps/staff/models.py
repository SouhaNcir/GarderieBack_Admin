from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Staff(models.Model):
    class RoleChoices(models.TextChoices):
        EDUCATOR = 'educator', 'Educator'
        ASSISTANT = 'assistant', 'Assistant'
        DIRECTOR = 'director', 'Director'

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='staff_profile'
    )
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=RoleChoices.choices)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField()
    # Structured address fields
    street_address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=120, blank=True)
    state = models.CharField(max_length=120, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    # Identification and documents
    cin_card = models.CharField(max_length=50, blank=True)
    passport_number = models.CharField(max_length=50, blank=True)
    cv = models.FileField(upload_to='staff/documents/cv/', null=True, blank=True)
    certificate = models.FileField(upload_to='staff/documents/certificates/', null=True, blank=True)
    diploma = models.FileField(upload_to='staff/documents/diplomas/', null=True, blank=True)
    # Groups this staff is assigned to (M2M to Group)
    groups = models.ManyToManyField('children.Group', blank=True, related_name='staff')
    # Monthly salary
    monthly_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # Emergency contacts for staff: list of {full_name, role, phone, notes}
    emergency_contacts = models.JSONField(default=list, blank=True)
    hire_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'staff'
        ordering = ['last_name', 'first_name']
        verbose_name = 'Staff'
        verbose_name_plural = 'Staff'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def assigned_children_count(self):
        return self.assigned_children.filter(is_active=True).count()
