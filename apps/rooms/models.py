from django.db import models


class Room(models.Model):
    """Model for nursery rooms/classes"""
    GROUP_CHOICES = [
        ('Bebes', 'Bébés'),
        ('Petits', 'Petits'),
        ('Moyens', 'Moyens'),
        ('Grands', 'Grands'),
        ('Multi', 'Multi-âge'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Nom de la salle")
    group = models.CharField(max_length=50, choices=GROUP_CHOICES, verbose_name="Groupe d'âge")
    capacity = models.PositiveIntegerField(default=10, verbose_name="Capacité")
    description = models.TextField(blank=True, verbose_name="Description")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Salle"
        verbose_name_plural = "Salles"
        ordering = ['group', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.group})"
