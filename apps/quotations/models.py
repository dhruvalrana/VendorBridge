from django.db import models
from decimal import Decimal

class Quotation(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        SUBMITTED = 'submitted', 'Submitted'
        UNDER_REVIEW = 'under_review', 'Under Review'
        SELECTED = 'selected', 'Selected'
        REJECTED = 'rejected', 'Rejected'

    rfq = models.ForeignKey('rfq.RFQ', on_delete=models.CASCADE, related_name='quotations')
    vendor = models.ForeignKey('vendors.Vendor', on_delete=models.CASCADE, related_name='quotations')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    delivery_date = models.DateField()
    delivery_terms = models.TextField(blank=True)
    validity_days = models.PositiveIntegerField(default=30)
    notes = models.TextField(blank=True)

    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))

    submitted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('rfq', 'vendor')

    def __str__(self):
        return f"Quotation from {self.vendor.company_name} for {self.rfq.rfq_number}"

    def update_totals(self):
        """Aggregate totals across all items"""
        items = self.items.all()
        subtotal = sum(item.line_total for item in items)
        tax_amount = sum(item.line_total * (item.gst_percentage / Decimal('100.00')) for item in items)
        self.subtotal = Decimal(str(subtotal))
        self.tax_amount = Decimal(str(tax_amount))
        self.total_amount = self.subtotal + self.tax_amount
        Quotation.objects.filter(pk=self.pk).update(
            subtotal=self.subtotal,
            tax_amount=self.tax_amount,
            total_amount=self.total_amount
        )

class QuotationItem(models.Model):
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name='items')
    rfq_item = models.ForeignKey('rfq.RFQItem', on_delete=models.CASCADE)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    gst_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('18.00'))
    line_total = models.DecimalField(max_digits=14, decimal_places=2)

    def save(self, *args, **kwargs):
        self.line_total = Decimal(str(self.unit_price)) * Decimal(str(self.quantity))
        super().save(*args, **kwargs)
        self.quotation.update_totals()

    def __str__(self):
        return f"{self.rfq_item.item_name} - {self.unit_price} x {self.quantity}"
