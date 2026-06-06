from django.views.generic import ListView, DetailView, View
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from core.mixins import RoleRequiredMixin
from .models import PurchaseOrder

class POListView(RoleRequiredMixin, ListView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = PurchaseOrder
    template_name = 'purchase_orders/list.html'
    context_object_name = 'pos'

    def get_queryset(self):
        user = self.request.user
        if user.is_vendor():
            if not user.vendor_profile:
                return PurchaseOrder.objects.none()
            return PurchaseOrder.objects.filter(vendor=user.vendor_profile).select_related('vendor', 'created_by').order_by('-created_at')
        return PurchaseOrder.objects.select_related('vendor', 'created_by').all().order_by('-created_at')

class PODetailView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = PurchaseOrder
    template_name = 'purchase_orders/detail.html'
    context_object_name = 'po'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        po = self.get_object()
        ctx['invoice'] = getattr(po, 'invoice', None)
        return ctx

class POIssueView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'admin']

    def post(self, request, pk):
        po = get_object_or_404(PurchaseOrder, pk=pk)
        if po.status == PurchaseOrder.Status.DRAFT:
            po.status = PurchaseOrder.Status.ISSUED
            po.issued_at = timezone.now()
            po.save()

            # Create notification for vendor
            vendor_user = getattr(po.vendor, 'user_account', None)
            if vendor_user:
                from apps.activity.models import Notification
                Notification.objects.create(
                    recipient=vendor_user,
                    notif_type=Notification.NotifType.GENERAL,
                    title=f"New PO Issued: {po.po_number}",
                    message=f"Purchase Order {po.po_number} has been issued to you. Please acknowledge it.",
                    related_url=reverse('purchase_orders:detail', kwargs={'pk': po.pk})
                )

            # Audit log
            from apps.activity.models import ActivityLog
            ActivityLog.objects.create(
                user=request.user,
                action=f"Issued Purchase Order {po.po_number}",
                module="purchase_orders",
                entity_id=po.pk,
                entity_repr=str(po)
            )

            messages.success(request, f"Purchase Order {po.po_number} has been successfully issued to {po.vendor.company_name}.")
        return redirect('purchase_orders:detail', pk=po.pk)

class POAcknowledgeView(RoleRequiredMixin, View):
    allowed_roles = ['vendor']

    def post(self, request, pk):
        po = get_object_or_404(PurchaseOrder, pk=pk)
        if po.status == PurchaseOrder.Status.ISSUED and request.user.vendor_profile == po.vendor:
            po.status = PurchaseOrder.Status.ACKNOWLEDGED
            po.save()

            # Notify procurement officer
            from apps.activity.models import Notification
            Notification.objects.create(
                recipient=po.created_by,
                notif_type=Notification.NotifType.GENERAL,
                title=f"PO Acknowledged: {po.po_number}",
                message=f"Vendor {po.vendor.company_name} has acknowledged Purchase Order {po.po_number}.",
                related_url=reverse('purchase_orders:detail', kwargs={'pk': po.pk})
            )

            # Audit log
            from apps.activity.models import ActivityLog
            ActivityLog.objects.create(
                user=request.user,
                action=f"Acknowledged Purchase Order {po.po_number}",
                module="purchase_orders",
                entity_id=po.pk,
                entity_repr=str(po)
            )

            messages.success(request, f"You have acknowledged Purchase Order {po.po_number}.")
        else:
            messages.error(request, "Acknowledging this PO is not permitted or invalid status.")
        return redirect('purchase_orders:detail', pk=po.pk)


class POInvoiceDocumentView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = PurchaseOrder
    template_name = 'purchase_orders/detail.html'
    context_object_name = 'po'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        po = self.get_object()
        ctx['invoice'] = getattr(po, 'invoice', None)
        return ctx
