from django.db import models
from django.contrib.auth.models import AbstractUser

class UserRole(models.TextChoices):
    ADMIN = 'admin', 'Admin'
    PROCUREMENT_OFFICER = 'officer', 'Procurement Officer'
    MANAGER = 'manager', 'Manager / Approver'
    VENDOR = 'vendor', 'Vendor'

class User(AbstractUser):
    role = models.CharField(max_length=20, choices=UserRole.choices)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    additional_info = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    vendor_profile = models.OneToOneField(
        'vendors.Vendor', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='user_account'
    )

    def is_admin(self):
        return self.role == UserRole.ADMIN or self.is_superuser

    def is_officer(self):
        return self.role == UserRole.PROCUREMENT_OFFICER

    def is_manager(self):
        return self.role == UserRole.MANAGER

    def is_vendor(self):
        return self.role == UserRole.VENDOR
