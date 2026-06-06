from django.db import models

class VendorCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Vendor Categories"

    def __str__(self):
        return self.name

class Vendor(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        BLACKLISTED = 'blacklisted', 'Blacklisted'

    company_name = models.CharField(max_length=200)
    category = models.ForeignKey(VendorCategory, on_delete=models.SET_NULL, null=True, blank=True)
    gst_number = models.CharField(max_length=15, unique=True)
    pan_number = models.CharField(max_length=10, blank=True)

    contact_person = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    designation = models.CharField(max_length=100, blank=True)

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)

    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=30, blank=True)
    ifsc_code = models.CharField(max_length=11, blank=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)  # 0.00 – 5.00
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.company_name
