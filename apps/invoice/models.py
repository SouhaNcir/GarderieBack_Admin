from django.db import models
from django.utils import timezone
from apps.parents.models import Parent
from apps.children.models import Child


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
        ('overdue', 'Overdue'),
    ]
    
    invoice_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Invoice Number",
        blank=True
    )
    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE,
        related_name='invoices',
        verbose_name="Parent"
    )
    child = models.ForeignKey(
        Child,
        on_delete=models.SET_NULL,
        related_name='invoices',
        null=True,
        blank=True,
        verbose_name="Child"
    )
    issue_date = models.DateField(verbose_name="Issue Date")
    due_date = models.DateField(verbose_name="Due Date")
    payment_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Payment Date"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name="Status"
    )
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Subtotal"
    )
    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Tax Rate (%)"
    )
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Tax Amount"
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Total Amount"
    )
    paid_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Paid Amount"
    )
    notes = models.TextField(
        null=True,
        blank=True,
        verbose_name="Notes"
    )
    terms = models.TextField(
        null=True,
        blank=True,
        verbose_name="Terms & Conditions"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Invoice"
        verbose_name_plural = "Invoices"
        ordering = ['-issue_date']
        indexes = [
            models.Index(fields=['parent', 'status']),
            models.Index(fields=['invoice_number']),
            models.Index(fields=['issue_date']),
        ]
    
    def __str__(self):
        if self.parent:
            parent_name = f"{self.parent.first_name} {self.parent.last_name}"
        else:
            parent_name = "No Parent"
        return f"Invoice {self.invoice_number} - {parent_name} - {self.total}"
    
    def save(self, *args, **kwargs):
        if not self.invoice_number:
            year = timezone.now().year
            count = Invoice.objects.filter(
                invoice_number__startswith=f"INV-{year}-"
            ).count() + 1
            self.invoice_number = f"INV-{year}-{count:04d}"
        super().save(*args, **kwargs)
    
    def calculate_totals(self):
        """Calculate subtotal, tax and total"""
        self.subtotal = sum(item.amount for item in self.items.all())
        self.tax_amount = (self.subtotal * self.tax_rate) / 100
        self.total = self.subtotal + self.tax_amount
    
    @property
    def balance(self):
        return self.total - self.paid_amount
    
    @property
    def is_overdue(self):
        from django.utils import timezone
        if not self.due_date:
            return False
        return self.status in ['draft', 'sent'] and self.due_date < timezone.now().date()


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Invoice"
    )
    description = models.CharField(
        max_length=255,
        verbose_name="Description"
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        verbose_name="Quantity"
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Unit Price"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Amount"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Invoice Item"
        verbose_name_plural = "Invoice Items"
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.description} - {self.amount}"
    
    def save(self, *args, **kwargs):
        self.amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Update invoice totals
        self.invoice.calculate_totals()
        self.invoice.save()
