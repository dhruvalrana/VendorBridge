from django.db import models
from django.conf import settings

class ActivityLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    module = models.CharField(max_length=50)  # 'rfq', 'vendor', 'invoice', etc.
    entity_id = models.PositiveIntegerField(null=True, blank=True)
    entity_repr = models.CharField(max_length=255, blank=True)  # human-readable name
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        user_str = self.user.username if self.user else "System"
        return f"{user_str} - {self.action} on {self.module} ({self.entity_repr})"

class Notification(models.Model):
    class NotifType(models.TextChoices):
        RFQ = 'rfq', 'RFQ Update'
        QUOTATION = 'quotation', 'Quotation'
        APPROVAL = 'approval', 'Approval'
        INVOICE = 'invoice', 'Invoice'
        GENERAL = 'general', 'General'

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    notif_type = models.CharField(max_length=20, choices=NotifType.choices)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    related_url = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notif for {self.recipient.username} - {self.title} (Read: {self.is_read})"
