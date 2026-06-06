import os
from celery import shared_task
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils import timezone
from .models import Invoice

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except Exception:
    WEASYPRINT_AVAILABLE = False

@shared_task
def send_invoice_email(invoice_id, recipient_email, custom_message=''):
    invoice = Invoice.objects.select_related('vendor', 'purchase_order').get(pk=invoice_id)
    
    body = custom_message or f"Dear Partner,\n\nPlease find attached invoice {invoice.invoice_number} for PO {invoice.purchase_order.po_number}.\n\nBest regards,\nProcurement Team"
    
    email = EmailMessage(
        subject=f"Invoice {invoice.invoice_number} from VendorBridge",
        body=body,
        to=[recipient_email]
    )
    
    if WEASYPRINT_AVAILABLE:
        try:
            html_string = render_to_string('invoices/print.html', {'invoice': invoice, 'pdf_mode': True})
            pdf_bytes = HTML(string=html_string).write_pdf()
            email.attach(f"Invoice-{invoice.invoice_number}.pdf", pdf_bytes, 'application/pdf')
        except Exception:
            email.body += "\n\n[System Note: Invoice attachment failed to render. Please log in to download the print copy.]"
    else:
        email.body += "\n\n[System Note: Invoice attachment rendering unavailable. Please log in to download the print copy.]"

    email.send()
    
    # Update state
    invoice.email_sent_at = timezone.now()
    if invoice.status == Invoice.Status.DRAFT:
        invoice.status = Invoice.Status.SENT
    invoice.save()
