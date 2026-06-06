from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from apps.rfq.models import RFQ
from apps.vendors.models import Vendor
from apps.quotations.models import Quotation
from apps.purchase_orders.models import PurchaseOrder
from apps.invoices.models import Invoice
from apps.approvals.models import ApprovalRequest
from apps.activity.models import ActivityLog

class DashboardIndexView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user

        # Fetch recent logs (visible to all, but scoped to role if needed)
        ctx['recent_activity'] = ActivityLog.objects.select_related('user').all()[:6]

        if user.is_superuser or user.role == 'admin':
            ctx['total_vendors'] = Vendor.objects.count()
            ctx['total_rfqs'] = RFQ.objects.count()
            ctx['total_pos'] = PurchaseOrder.objects.count()
            ctx['total_invoices'] = Invoice.objects.count()
            ctx['pending_approvals_count'] = ApprovalRequest.objects.filter(status='pending').count()
            ctx['recent_rfqs'] = RFQ.objects.all().order_by('-id')[:5]
            ctx['recent_vendors'] = Vendor.objects.all().order_by('-id')[:5]

        elif user.role == 'officer':
            ctx['total_vendors'] = Vendor.objects.count()
            ctx['open_rfqs_count'] = RFQ.objects.filter(status='open').count()
            ctx['draft_rfqs_count'] = RFQ.objects.filter(status='draft').count()
            ctx['pending_approvals_count'] = ApprovalRequest.objects.filter(status='pending').count()
            ctx['recent_rfqs'] = RFQ.objects.filter(created_by=user).order_by('-id')[:5]
            ctx['recent_vendors'] = Vendor.objects.filter(status='active').order_by('-id')[:5]
            ctx['recent_pos'] = PurchaseOrder.objects.filter(created_by=user).order_by('-id')[:5]

        elif user.role == 'manager':
            # Manager statistics
            ctx['assigned_approvals'] = ApprovalRequest.objects.filter(assigned_to=user, status='pending').order_by('-requested_at')
            ctx['pending_approvals_count'] = ctx['assigned_approvals'].count()
            ctx['completed_approvals_count'] = ApprovalRequest.objects.filter(assigned_to=user, status__in=['approved', 'rejected']).count()
            ctx['recent_pos'] = PurchaseOrder.objects.all().order_by('-id')[:5]
            ctx['recent_invoices'] = Invoice.objects.all().order_by('-id')[:5]

        elif user.role == 'vendor':
            vendor = user.vendor_profile
            if vendor:
                ctx['vendor'] = vendor
                ctx['invited_rfqs'] = RFQ.objects.filter(invited_vendors=vendor, status='open').order_by('-deadline')[:5]
                ctx['invited_rfqs_count'] = RFQ.objects.filter(invited_vendors=vendor, status='open').count()
                
                ctx['submitted_quotes'] = Quotation.objects.filter(vendor=vendor).order_by('-updated_at')[:5]
                ctx['submitted_quotes_count'] = Quotation.objects.filter(vendor=vendor, status='submitted').count()
                
                ctx['recent_pos'] = PurchaseOrder.objects.filter(vendor=vendor).order_by('-created_at')[:5]
                ctx['recent_pos_count'] = PurchaseOrder.objects.filter(vendor=vendor, status='issued').count()
                
                ctx['recent_invoices'] = Invoice.objects.filter(vendor=vendor).order_by('-id')[:5]
                ctx['pending_invoices_count'] = Invoice.objects.filter(vendor=vendor, status__in=['draft', 'sent']).count()
            else:
                ctx['vendor'] = None
                ctx['invited_rfqs'] = []
                ctx['submitted_quotes'] = []
                ctx['recent_pos'] = []
                ctx['recent_invoices'] = []

        return ctx
