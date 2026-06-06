from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from apps.rfq.models import RFQ
from apps.approvals.models import ApprovalRequest
from apps.activity.models import Notification
from django.core.mail import send_mail
from django.urls import reverse

@receiver(post_save, sender=RFQ)
def rfq_sent_notify_vendors(sender, instance, created, **kwargs):
    """When RFQ status changes to OPEN, notify all invited vendors"""
    if instance.status == RFQ.Status.OPEN:
        for vendor in instance.invited_vendors.all():
            # 1. Create in-app Notification for vendor user if available
            user_account = getattr(vendor, 'user_account', None)
            if user_account:
                Notification.objects.create(
                    recipient=user_account,
                    notif_type=Notification.NotifType.RFQ,
                    title=f"New RFQ Invitation: {instance.rfq_number}",
                    message=f"You have been invited to submit a quotation for: {instance.title}. The deadline is {instance.deadline}.",
                    related_url=reverse('quotations:submit_quotation', kwargs={'rfq_pk': instance.pk})
                )
            
            # 2. Send email notification
            try:
                send_mail(
                    subject=f"Invitation to Quote: {instance.rfq_number}",
                    message=f"Dear {vendor.company_name},\n\nYou have been invited to quote for '{instance.title}'. Please log in to your VendorBridge portal to submit your quotation before {instance.deadline}.\n\nBest regards,\nProcurement Team",
                    from_email="no-reply@vendorbridge.com",
                    recipient_list=[vendor.email],
                    fail_silently=True
                )
            except Exception as e:
                # Log email errors silently during local dev
                pass

@receiver(post_save, sender=ApprovalRequest)
def approval_decided_notify(sender, instance, created, **kwargs):
    """Notify procurement officer of approval decision"""
    # Note: process_approval function handles notification explicitly,
    # but we keep this signal fallback for direct database status updates.
    if not created and instance.status in ['approved', 'rejected'] and instance.decided_at:
        # Check if notification already exists to avoid duplicates
        existing = Notification.objects.filter(
            recipient=instance.requested_by,
            notif_type=Notification.NotifType.APPROVAL,
            title__contains=instance.status.capitalize(),
            created_at__gte=instance.decided_at - timezone.timedelta(seconds=5)
        ).exists() if hasattr(instance, 'decided_at') else False

        if not existing:
            Notification.objects.create(
                recipient=instance.requested_by,
                notif_type=Notification.NotifType.APPROVAL,
                title=f"Approval Request {instance.status.capitalize()}",
                message=f"Your approval request for {instance.quotation.rfq.title} has been {instance.status}.",
                related_url=reverse('rfq:detail', kwargs={'pk': instance.quotation.rfq.pk})
            )
