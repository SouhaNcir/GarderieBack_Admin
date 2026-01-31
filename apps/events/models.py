from django.db import models


class Event(models.Model):
    FREQUENCY_CHOICES = [
        ('Once', 'Une fois'),
        ('Weekly', 'Hebdomadaire'),
        ('Monthly', 'Mensuel'),
        ('Yearly', 'Annuel'),
    ]
    
    PARTICIPATION_CHOICES = [
        ('Free', 'Gratuit'),
        ('Paid', 'Payant'),
    ]
    
    STATUS_CHOICES = [
        ('Upcoming', 'À venir'),
        ('Ongoing', 'En cours'),
        ('Completed', 'Terminé'),
        ('Cancelled', 'Annulé'),
    ]
    
    CATEGORY_CHOICES = [
        ('Announcement', 'Annonce'),
        ('Holiday', 'Vacances'),
        ('Activity', 'Activité'),
        ('Meeting', 'Réunion'),
        ('Other', 'Autre'),
    ]
    
    AUDIENCE_CHOICES = [
        ('Parents', 'Parents'),
        ('Staff', 'Personnel'),
    ]
    
    title = models.CharField(max_length=255, verbose_name="Titre")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    event_date = models.DateField(verbose_name="Date de l'événement", null=True, blank=True)
    event_time = models.TimeField(verbose_name="Heure de l'événement", null=True, blank=True)
    location = models.CharField(max_length=255, blank=True, null=True, verbose_name="Lieu")
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='Announcement',
        verbose_name="Catégorie"
    )
    frequency = models.CharField(
        max_length=10,
        choices=FREQUENCY_CHOICES,
        default='Once',
        verbose_name="Fréquence"
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='Upcoming',
        verbose_name="Statut"
    )
    participation_type = models.CharField(
        max_length=10,
        choices=PARTICIPATION_CHOICES,
        default='Free',
        verbose_name="Type de participation"
    )
    price_per_child = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix par enfant"
    )
    max_participants = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Participants maximum"
    )
    target_audience = models.JSONField(
        default=list,
        verbose_name="Public cible",
        help_text="Liste des audiences: Parents, Staff"
    )
    send_email_notification = models.BooleanField(
        default=True,
        verbose_name="Envoyer notification email"
    )
    send_sms_notification = models.BooleanField(
        default=False,
        verbose_name="Envoyer notification SMS"
    )
    additional_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Notes supplémentaires"
    )
    poster = models.ImageField(
        upload_to='events/',
        null=True,
        blank=True,
        verbose_name="Affiche"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Événement"
        verbose_name_plural = "Événements"
        ordering = ['-event_date']
    
    def __str__(self):
        return self.title


class EventReminder(models.Model):
    PERIOD_CHOICES = [
        ('1_hour', '1 Hour Before'),
        ('6_hours', '6 Hours Before'),
        ('12_hours', '12 Hours Before'),
        ('1_day', '1 Day Before'),
        ('2_days', '2 Days Before'),
        ('3_days', '3 Days Before'),
        ('1_week', '1 Week Before'),
    ]
    
    event = models.OneToOneField(
        Event,
        on_delete=models.CASCADE,
        related_name='reminder',
        verbose_name="Event"
    )
    reminder_period = models.CharField(
        max_length=20,
        choices=PERIOD_CHOICES,
        default='1_day',
        verbose_name="Reminder Period"
    )
    reminder_time = models.TimeField(
        verbose_name="Reminder Time",
        help_text="Time of day to send the reminder"
    )
    is_enabled = models.BooleanField(
        default=True,
        verbose_name="Enabled"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Event Reminder"
        verbose_name_plural = "Event Reminders"
    
    def __str__(self):
        return f"Reminder for {self.event.title}"
