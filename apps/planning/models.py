from django.db import models
from apps.staff.models import Staff
from apps.rooms.models import Room


class Assignment(models.Model):
    DAY_CHOICES = (
        (0, "Dimanche"),
        (1, "Lundi"),
        (2, "Mardi"),
        (3, "Mercredi"),
        (4, "Jeudi"),
        (5, "Vendredi"),
        (6, "Samedi"),
    )

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name="assignments")
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="assignments")
    day = models.IntegerField(choices=DAY_CHOICES)
    start = models.TimeField()
    end = models.TimeField()
    role = models.CharField(max_length=50, blank=True)
    group = models.CharField(max_length=80, blank=True)
    activities = models.JSONField(default=list, blank=True)
    is_present = models.BooleanField(default=True, help_text="Indique si l'éducateur est présent")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["day", "start"]

    def __str__(self) -> str:
        return f"{self.staff} - {self.day} {self.start}-{self.end} ({self.room})"
