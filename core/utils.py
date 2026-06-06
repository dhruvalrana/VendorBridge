from django.utils import timezone
import random
import string
from decimal import Decimal

def generate_rfq_number():
    date_str = timezone.now().strftime('%Y%m%d')
    suffix = ''.join(random.choices(string.digits, k=4))
    return f'VB-RFQ-{date_str}-{suffix}'

def generate_po_number():
    date_str = timezone.now().strftime('%Y%m%d')
    suffix = ''.join(random.choices(string.digits, k=4))
    return f'VB-PO-{date_str}-{suffix}'

def generate_invoice_number():
    from apps.invoices.models import Invoice
    last = Invoice.objects.order_by('-id').first()
    next_num = (last.id + 1) if last else 1
    return f'VB-INV-{next_num:04d}'

def calculate_taxes(subtotal, gst_percentage=18):
    """
    IGST for interstate, CGST+SGST for intrastate.
    For local runs, we will divide GST equally between CGST and SGST.
    """
    gst_rate = Decimal(str(gst_percentage)) / Decimal('100')
    total_gst = subtotal * gst_rate
    half_gst = total_gst / 2
    return {
        'cgst': half_gst,
        'sgst': half_gst,
        'igst': Decimal('0.00'),
        'total_gst': total_gst
    }
