from django.views.generic import ListView, DetailView, View
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponse
from django.template.loader import render_to_string
from core.mixins import RoleRequiredMixin
from apps.purchase_orders.models import PurchaseOrder
from .models import Invoice

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except Exception:
    WEASYPRINT_AVAILABLE = False

class InvoiceListView(RoleRequiredMixin, ListView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = Invoice
    template_name = 'invoices/list.html'
    context_object_name = 'invoices'

    def get_queryset(self):
        user = self.request.user
        if user.is_vendor():
            if not user.vendor_profile:
                return Invoice.objects.none()
            return Invoice.objects.filter(vendor=user.vendor_profile).select_related('purchase_order', 'vendor').order_by('-id')
        return Invoice.objects.select_related('purchase_order', 'vendor').all().order_by('-id')

class InvoiceDetailView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = Invoice

    def get(self, request, *args, **kwargs):
        invoice = self.get_object()
        return redirect('purchase_orders:document', pk=invoice.purchase_order.pk)

class InvoiceCreateView(RoleRequiredMixin, View):
    allowed_roles = ['vendor']

    def post(self, request, po_pk):
        po = get_object_or_404(PurchaseOrder, pk=po_pk)
        
        # Guard: check if invoice already exists
        if hasattr(po, 'invoice'):
            messages.error(request, "An invoice has already been generated for this Purchase Order.")
            return redirect('purchase_orders:detail', pk=po.pk)
            
        # Verify vendor ownership
        if request.user.vendor_profile != po.vendor:
            messages.error(request, "You do not have permission to invoice this Purchase Order.")
            return redirect('purchase_orders:detail', pk=po.pk)

        # Create Invoice copy from PO
        invoice = Invoice.objects.create(
            purchase_order=po,
            vendor=po.vendor,
            created_by=request.user,
            status=Invoice.Status.DRAFT,
            due_date=timezone.now().date() + timezone.timedelta(days=30),
            subtotal=po.subtotal,
            cgst=po.cgst,
            sgst=po.sgst,
            igst=po.igst,
            total_amount=po.total_amount
        )
        
        messages.success(request, f"Invoice {invoice.invoice_number} generated as Draft. Review and click submit to dispatch.")
        return redirect('invoices:detail', pk=invoice.pk)

class InvoiceSubmitView(RoleRequiredMixin, View):
    allowed_roles = ['vendor']

    def post(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        if invoice.vendor != request.user.vendor_profile:
            messages.error(request, "Permission denied.")
            return redirect('invoices:detail', pk=invoice.pk)
            
        if invoice.status == Invoice.Status.DRAFT:
            invoice.status = Invoice.Status.SENT
            invoice.save()
            
            # Notify procurement officer
            from apps.activity.models import Notification
            Notification.objects.create(
                recipient=invoice.purchase_order.created_by,
                notif_type=Notification.NotifType.INVOICE,
                title=f"New Invoice Submitted: {invoice.invoice_number}",
                message=f"Vendor {invoice.vendor.company_name} has submitted invoice {invoice.invoice_number} for PO {invoice.purchase_order.po_number}.",
                related_url=reverse('invoices:detail', kwargs={'pk': invoice.pk})
            )

            # Audit log
            from apps.activity.models import ActivityLog
            ActivityLog.objects.create(
                user=request.user,
                action=f"Submitted Invoice {invoice.invoice_number}",
                module="invoices",
                entity_id=invoice.pk,
                entity_repr=str(invoice)
            )
            
            messages.success(request, "Invoice submitted to procurement.")
        return redirect('invoices:detail', pk=invoice.pk)

class InvoicePrintView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = Invoice
    template_name = 'invoices/print.html'
    context_object_name = 'invoice'

class InvoicePDFView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']

    def get(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        
        if WEASYPRINT_AVAILABLE:
            try:
                html_string = render_to_string('invoices/print.html', {'invoice': invoice, 'pdf_mode': True}, request=request)
                pdf_file = HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf()
                response = HttpResponse(pdf_file, content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="Invoice-{invoice.invoice_number}.pdf"'
                return response
            except Exception as e:
                # Fallback on WeasyPrint error (e.g. missing GTK runtime DLLs)
                pass
                
        # Graceful Fallback: Render printable HTML template with auto-trigger window.print()
        messages.info(request, "WeasyPrint C-libraries are not configured on this machine. Opening print dialog...")
        return render(request, 'invoices/print.html', {'invoice': invoice, 'auto_print': True})

class InvoiceMarkPaidView(RoleRequiredMixin, View):
    allowed_roles = ['manager', 'admin', 'officer']

    def post(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        if invoice.status in [Invoice.Status.SENT, Invoice.Status.DRAFT]:
            invoice.status = Invoice.Status.PAID
            invoice.paid_at = timezone.now()
            invoice.save()

            # Mark PO as Completed
            po = invoice.purchase_order
            po.status = PurchaseOrder.Status.COMPLETED
            po.save()

            # Notify vendor
            vendor_user = getattr(invoice.vendor, 'user_account', None)
            if vendor_user:
                from apps.activity.models import Notification
                Notification.objects.create(
                    recipient=vendor_user,
                    notif_type=Notification.NotifType.INVOICE,
                    title=f"Invoice Paid: {invoice.invoice_number}",
                    message=f"Procurement has recorded a payment for Invoice {invoice.invoice_number}.",
                    related_url=reverse('invoices:detail', kwargs={'pk': invoice.pk})
                )

            # Audit log
            from apps.activity.models import ActivityLog
            ActivityLog.objects.create(
                user=request.user,
                action=f"Marked Invoice {invoice.invoice_number} as Paid",
                module="invoices",
                entity_id=invoice.pk,
                entity_repr=str(invoice)
            )

            messages.success(request, f"Invoice {invoice.invoice_number} marked as Paid. Related Purchase Order {po.po_number} marked as Completed.")
        return redirect('invoices:detail', pk=invoice.pk)

class InvoiceSendEmailView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'admin']

    def post(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        recipient_email = request.POST.get('email', invoice.vendor.email)
        custom_message = request.POST.get('message', '')

        # Trigger our celery task synchronously (Celery is in eager mode)
        from .tasks import send_invoice_email
        send_invoice_email(invoice.id, recipient_email, custom_message)
        
        messages.success(request, f"Invoice email queued and sent to {recipient_email}.")
        return redirect('invoices:detail', pk=invoice.pk)
