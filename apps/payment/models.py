from django.db import models
from apps.parents.models import Parent
from apps.children.models import Child


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('check', 'Check'),
        ('mobile_money', 'Mobile Money'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('partially_paid', 'Partially Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_TYPE_CHOICES = [
        ('tuition', 'Tuition'),
        ('event_fee', 'Event Fee'),
        ('activity_fee', 'Activity Fee'),
        ('other', 'Other'),
    ]
    
    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name="Parent"
    )
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        related_name='payments',
        null=True,
        blank=True,
        verbose_name="Child"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Amount"
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Amount Paid"
    )
    payment_type = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE_CHOICES,
        default='tuition',
        verbose_name="Payment Type"
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending',
        verbose_name="Status"
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        null=True,
        blank=True,
        verbose_name="Payment Method"
    )
    due_date = models.DateField(
        verbose_name="Due Date"
    )
    payment_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Payment Date"
    )
    description = models.TextField(
        null=True,
        blank=True,
        verbose_name="Description"
    )
    reference_number = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        unique=True,
        verbose_name="Reference Number"
    )
    notes = models.TextField(
        null=True,
        blank=True,
        verbose_name="Notes"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"
        ordering = ['-due_date']
        indexes = [
            models.Index(fields=['parent', 'status']),
            models.Index(fields=['status', 'due_date']),
            models.Index(fields=['payment_date']),
        ]
    
    def __str__(self):
        if self.parent:
            parent_name = f"{self.parent.first_name} {self.parent.last_name}"
        else:
            parent_name = "No Parent"
        return f"{parent_name} - {self.get_payment_type_display()} - {self.amount} - {self.get_status_display()}"
    
    @property
    def balance(self):
        return self.amount - self.amount_paid
    
    @property
    def is_overdue(self):
        from django.utils import timezone
        if not self.due_date:
            return False
        return self.status == 'pending' and self.due_date < timezone.now().date()


class PaymentPlan(models.Model):
    FREQUENCY_CHOICES = [
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('semi_annual', 'Semi-Annual'),
        ('annual', 'Annual'),
    ]
    
    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE,
        related_name='payment_plans',
        verbose_name="Parent"
    )
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        related_name='payment_plans',
        null=True,
        blank=True,
        verbose_name="Child"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Monthly Amount"
    )
    frequency = models.CharField(
        max_length=20,
        choices=FREQUENCY_CHOICES,
        default='monthly',
        verbose_name="Frequency"
    )
    start_date = models.DateField(verbose_name="Start Date")
    end_date = models.DateField(null=True, blank=True, verbose_name="End Date")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    description = models.TextField(
        null=True,
        blank=True,
        verbose_name="Description"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Payment Plan"
        verbose_name_plural = "Payment Plans"
        ordering = ['-start_date']
    
    def __str__(self):
        if self.parent:
            parent_name = f"{self.parent.first_name}"
        else:
            parent_name = "No Parent"
        return f"{parent_name} - {self.get_frequency_display()} - {self.amount}"
