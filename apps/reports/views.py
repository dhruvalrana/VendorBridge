from django.views.generic import TemplateView
from django.db.models import Sum, Count, Avg, F, ExpressionWrapper, DurationField
from django.db.models.functions import TruncMonth
from core.mixins import RoleRequiredMixin
from apps.invoices.models import Invoice
from apps.vendors.models import Vendor
from apps.rfq.models import RFQ
from apps.purchase_orders.models import PurchaseOrder
from apps.approvals.models import ApprovalRequest

class ReportsDashboardView(RoleRequiredMixin, TemplateView):
    allowed_roles = ['officer', 'manager', 'admin']
    template_name = 'reports/index.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Monthly spend (invoices sent or paid)
        monthly_data = (
            Invoice.objects
            .filter(status__in=[Invoice.Status.SENT, Invoice.Status.PAID])
            .annotate(month=TruncMonth('issue_date'))
            .values('month')
            .annotate(total=Sum('total_amount'))
            .order_by('month')
        )
        ctx['monthly_spend'] = monthly_data

        # Vendor performance (top spend vendors)
        ctx['top_vendors'] = (
            Vendor.objects
            .annotate(total_po_value=Sum('purchase_orders__total_amount'))
            .filter(total_po_value__isnull=False)
            .order_by('-total_po_value')[:5]
        )

        # RFQ conversion rate
        total_rfqs = RFQ.objects.count()
        converted = PurchaseOrder.objects.count()
        ctx['conversion_rate'] = round((converted / total_rfqs * 100), 1) if total_rfqs else 0
        ctx['total_rfqs'] = total_rfqs
        ctx['total_pos'] = converted

        # KPIs
        ctx['total_spend'] = Invoice.objects.filter(status=Invoice.Status.PAID).aggregate(t=Sum('total_amount'))['t'] or 0
        ctx['total_invoiced'] = Invoice.objects.aggregate(t=Sum('total_amount'))['t'] or 0
        
        # Avg approval duration
        avg_dur = ApprovalRequest.objects.filter(
            decided_at__isnull=False
        ).annotate(
            duration=ExpressionWrapper(
                F('decided_at') - F('requested_at'),
                output_field=DurationField()
            )
        ).aggregate(avg=Avg('duration'))['avg']
        
        # Format duration to readable hours
        if avg_dur:
            hours = avg_dur.total_seconds() / 3600
            ctx['avg_approval_time'] = f"{hours:.1f} hrs"
        else:
            ctx['avg_approval_time'] = "N/A"

        return ctx
