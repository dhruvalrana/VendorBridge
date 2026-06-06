from django.utils import timezone
from django.urls import reverse
from decimal import Decimal
from apps.accounts.models import User
from apps.activity.models import Notification, ActivityLog
from apps.approvals.models import ApprovalRequest
from apps.purchase_orders.models import PurchaseOrder, POItem

def initiate_approval(quotation, requested_by):
    """Create ApprovalRequest and notify managers"""
    managers = User.objects.filter(role='manager', is_active=True)
    
    # Try to assign to the first manager, or None
    assigned_manager = managers.first()
    
    approval = ApprovalRequest.objects.create(
        quotation=quotation,
        requested_by=requested_by,
        assigned_to=assigned_manager,
        status='pending'
    )
    
    # Send in-app notification
    for manager in managers:
        Notification.objects.create(
            recipient=manager,
            notif_type=Notification.NotifType.APPROVAL,
            title=f"Approval Required: {quotation.rfq.title}",
            message=f"Quotation from {quotation.vendor.company_name} for RFQ {quotation.rfq.rfq_number} awaits your approval.",
            related_url=reverse('approvals:detail', kwargs={'pk': approval.pk})
        )
    return approval

def create_purchase_order(approval):
    """Auto-generate PurchaseOrder from an approved ApprovalRequest"""
    quotation = approval.quotation
    
    # Determine delivery terms and default addresses
    delivery_address = quotation.delivery_terms or "VendorBridge Corporate HQ, 1st Main Road, Tech Park, Bangalore, 560001"
    terms_conditions = "1. Delivery must be done within the specified delivery date.\n2. Payment terms: 30 days post invoice receipt.\n3. All items must conform to specs."
    
    # Create PO
    po = PurchaseOrder.objects.create(
        approval=approval,
        quotation=quotation,
        vendor=quotation.vendor,
        created_by=approval.requested_by,
        status=PurchaseOrder.Status.DRAFT,
        subtotal=quotation.subtotal,
        cgst=quotation.tax_amount / Decimal('2.00'),
        sgst=quotation.tax_amount / Decimal('2.00'),
        igst=Decimal('0.00'),
        total_amount=quotation.total_amount,
        delivery_address=delivery_address,
        terms_conditions=terms_conditions
    )
    
    # Copy line items
    for item in quotation.items.all():
        POItem.objects.create(
            po=po,
            item_name=item.rfq_item.item_name,
            specification=item.rfq_item.specification,
            quantity=item.quantity,
            unit=item.rfq_item.unit,
            unit_price=item.unit_price,
            gst_percentage=item.gst_percentage,
            line_total=item.line_total
        )
    return po

def process_approval(approval, action, remarks, acted_by):
    """Approve or reject an approval request. On approve, auto-generate PO."""
    approval.status = action  # 'approved' or 'rejected'
    approval.remarks = remarks
    approval.decided_at = timezone.now()
    approval.save()

    # Update quotation status
    quotation = approval.quotation
    if action == 'approved':
        quotation.status = 'selected'
        po = create_purchase_order(approval)
        notification_title = f"Approval Approved: PO {po.po_number} Created"
        notification_msg = f"Your approval request for {quotation.rfq.title} has been APPROVED. Purchase Order {po.po_number} has been generated."
        related_url = reverse('purchase_orders:detail', kwargs={'pk': po.pk})
    else:
        quotation.status = 'rejected'
        notification_title = f"Approval Rejected: {quotation.rfq.title}"
        notification_msg = f"Your approval request for {quotation.rfq.title} has been REJECTED. Remarks: {remarks}"
        related_url = reverse('rfq:detail', kwargs={'pk': quotation.rfq.pk})
        
    quotation.save()

    # Create notification for requester
    Notification.objects.create(
        recipient=approval.requested_by,
        notif_type=Notification.NotifType.APPROVAL,
        title=notification_title,
        message=notification_msg,
        related_url=related_url
    )
    
    # Write audit log
    x_forwarded_for = None
    ActivityLog.objects.create(
        user=acted_by,
        action=f"Processed approval Request ({action})",
        module="approvals",
        entity_id=approval.pk,
        entity_repr=str(approval),
    )
