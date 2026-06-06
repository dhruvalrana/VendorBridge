from django.db import models
from django.conf import settings
from core.utils import generate_po_number

class PurchaseOrder(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        ISSUED = 'issued', 'Issued'
        ACKNOWLEDGED = 'acknowledged', 'Acknowledged'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    po_number = models.CharField(max_length=30, unique=True, editable=False)
    approval = models.OneToOneField('approvals.ApprovalRequest', on_delete=models.CASCADE, related_name='purchase_order')
    quotation = models.OneToOneField('quotations.Quotation', on_delete=models.CASCADE, related_name='purchase_order')
    vendor = models.ForeignKey('vendors.Vendor', on_delete=models.CASCADE, related_name='purchase_orders')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    # Financials (copied from quotation at PO creation)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    cgst = models.DecimalField(max_digits=14, decimal_places=2)
    sgst = models.DecimalField(max_digits=14, decimal_places=2)
    igst = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2)

    delivery_address = models.TextField()
    terms_conditions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    issued_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.po_number:
            self.po_number = generate_po_number()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.po_number} - {self.vendor.company_name}"

class POItem(models.Model):
    po = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=255)
    hsn_code = models.CharField(max_length=20, blank=True)
    specification = models.TextField(blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    gst_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    line_total = models.DecimalField(max_digits=14, decimal_places=2)

    def __str__(self):
        return f"{self.item_name} - {self.line_total}"
