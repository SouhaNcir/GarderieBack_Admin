from django.db import models
from apps.children.models import Child
from apps.staff.models import Staff


class ChildAttendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('early_departure', 'Early Departure'),
    ]
    
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        related_name='attendances',
        verbose_name="Child"
    )
    date = models.DateField(verbose_name="Date")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name="Status"
    )
    arrival_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Arrival Time"
    )
    departure_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Departure Time"
    )
    absence_reason = models.TextField(
        null=True,
        blank=True,
        verbose_name="Absence Reason"
    )
    notes = models.TextField(
        null=True,
        blank=True,
        verbose_name="Notes"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Child Attendance"
        verbose_name_plural = "Child Attendances"
        unique_together = ('child', 'date')
        ordering = ['-date']
        indexes = [
            models.Index(fields=['child', 'date']),
            models.Index(fields=['date']),
        ]
    
    def __str__(self):
        return f"{self.child.first_name} {self.child.last_name} - {self.date} ({self.get_status_display()})"


class StaffAttendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('early_departure', 'Early Departure'),
    ]
    
    staff = models.ForeignKey(
        Staff,
        on_delete=models.CASCADE,
        related_name='attendances',
        verbose_name="Staff Member"
    )
    date = models.DateField(verbose_name="Date")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name="Status"
    )
    arrival_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Arrival Time"
    )
    departure_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Departure Time"
    )
    absence_reason = models.TextField(
        null=True,
        blank=True,
        verbose_name="Absence Reason"
    )
    notes = models.TextField(
        null=True,
        blank=True,
        verbose_name="Notes"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Staff Attendance"
        verbose_name_plural = "Staff Attendances"
        unique_together = ('staff', 'date')
        ordering = ['-date']
        indexes = [
            models.Index(fields=['staff', 'date']),
            models.Index(fields=['date']),
        ]
    
    def __str__(self):
        return f"{self.staff.first_name} {self.staff.last_name} - {self.date} ({self.get_status_display()})"
