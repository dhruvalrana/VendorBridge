from django.views.generic import View, TemplateView
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from core.mixins import RoleRequiredMixin
from apps.rfq.models import RFQ
from .models import Quotation, QuotationItem
from .forms import QuotationForm, QuotationItemFormSet
from apps.approvals.services import initiate_approval

class QuotationSubmitView(RoleRequiredMixin, View):
    allowed_roles = ['vendor']

    def get(self, request, rfq_pk):
        rfq = get_object_or_404(RFQ, pk=rfq_pk, status=RFQ.Status.OPEN)
        vendor = request.user.vendor_profile
        if not vendor:
            raise PermissionDenied("Your user account is not linked to any vendor profile.")

        # Check deadline
        if rfq.deadline < timezone.now():
            messages.error(request, "This RFQ has passed its deadline and is closed for submissions.")
            return redirect('rfq:detail', pk=rfq.pk)

        # Get or create quotation header
        quotation, created = Quotation.objects.get_or_create(
            rfq=rfq,
            vendor=vendor,
            defaults={
                'delivery_date': timezone.now().date() + timezone.timedelta(days=14),
                'status': Quotation.Status.DRAFT
            }
        )

        # Auto-create quotation items matching the RFQ items if they don't exist
        for rfq_item in rfq.items.all():
            QuotationItem.objects.get_or_create(
                quotation=quotation,
                rfq_item=rfq_item,
                defaults={
                    'unit_price': 0.00,
                    'quantity': rfq_item.quantity,
                    'gst_percentage': 18.00,
                    'line_total': 0.00
                }
            )

        form = QuotationForm(instance=quotation)
        formset = QuotationItemFormSet(instance=quotation)
        
        return render(request, 'quotations/submit.html', {
            'rfq': rfq,
            'quotation': quotation,
            'form': form,
            'formset': formset
        })

    def post(self, request, rfq_pk):
        rfq = get_object_or_404(RFQ, pk=rfq_pk, status=RFQ.Status.OPEN)
        vendor = request.user.vendor_profile
        if not vendor:
            raise PermissionDenied("Your user account is not linked to any vendor profile.")

        quotation = get_object_or_404(Quotation, rfq=rfq, vendor=vendor)
        form = QuotationForm(request.POST, instance=quotation)
        formset = QuotationItemFormSet(request.POST, instance=quotation)

        if form.is_valid() and formset.is_valid():
            quotation = form.save(commit=False)
            
            # If the user clicked "Submit Quotation"
            if 'submit_quote' in request.POST:
                quotation.status = Quotation.Status.SUBMITTED
                quotation.submitted_at = timezone.now()
                messages.success(request, f"Quotation for RFQ {rfq.rfq_number} has been submitted successfully!")
            else:
                messages.success(request, "Draft quotation saved successfully.")

            quotation.save()
            formset.save()
            quotation.update_totals()

            if quotation.status == Quotation.Status.SUBMITTED:
                # Audit log
                from apps.activity.models import ActivityLog
                ActivityLog.objects.create(
                    user=request.user,
                    action=f"Submitted Quotation for RFQ {rfq.rfq_number}",
                    module="quotations",
                    entity_id=quotation.pk,
                    entity_repr=str(quotation)
                )
                return redirect('dashboard:index')
                
            return redirect('quotations:submit_quotation', rfq_pk=rfq.pk)

        return render(request, 'quotations/submit.html', {
            'rfq': rfq,
            'quotation': quotation,
            'form': form,
            'formset': formset
        })

class QuotationCompareView(RoleRequiredMixin, TemplateView):
    allowed_roles = ['officer', 'manager', 'admin']
    template_name = 'quotations/compare.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        rfq_pk = self.kwargs.get('rfq_pk')
        rfq = get_object_or_404(RFQ, pk=rfq_pk)
        
        # Get all submitted quotations for comparison
        quotations = rfq.quotations.filter(
            status__in=[Quotation.Status.SUBMITTED, Quotation.Status.UNDER_REVIEW, Quotation.Status.SELECTED]
        ).select_related('vendor').prefetch_related('items__rfq_item')
        
        ctx['rfq'] = rfq
        ctx['quotations'] = quotations
        
        # Matrix comparison data
        items = rfq.items.all()
        ctx['rfq_items'] = items
        
        # Build structure: item -> {vendor_id: quotation_item}
        comparison_matrix = {}
        for rfq_item in items:
            comparison_matrix[rfq_item.id] = {}
            for quote in quotations:
                q_item = quote.items.filter(rfq_item=rfq_item).first()
                comparison_matrix[rfq_item.id][quote.vendor.id] = q_item
                
        ctx['comparison_matrix'] = comparison_matrix

        # Find the lowest quote based on total_amount
        lowest_quote = None
        if quotations:
            lowest_quote = min(quotations, key=lambda q: q.total_amount)
        ctx['lowest_quote'] = lowest_quote

        return ctx

class QuotationSelectView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'admin']

    def post(self, request, pk):
        quotation = get_object_or_404(Quotation, pk=pk)
        rfq = quotation.rfq

        # Ensure RFQ is open or under evaluation
        if rfq.status not in [RFQ.Status.OPEN, RFQ.Status.UNDER_EVALUATION]:
            messages.error(request, "Only quotations for open RFQs can be selected.")
            return redirect('rfq:detail', pk=rfq.pk)

        # Transition quotation and RFQ status
        quotation.status = Quotation.Status.UNDER_REVIEW
        quotation.save()
        
        rfq.status = RFQ.Status.UNDER_EVALUATION
        rfq.save()

        # Trigger approval engine
        initiate_approval(quotation, request.user)
        
        # Audit log
        from apps.activity.models import ActivityLog
        ActivityLog.objects.create(
            user=request.user,
            action=f"Selected Quotation from {quotation.vendor.company_name} for approval",
            module="quotations",
            entity_id=quotation.pk,
            entity_repr=str(quotation)
        )

        messages.success(request, f"Quotation from {quotation.vendor.company_name} selected. Approval request routed to manager.")
        return redirect('rfq:detail', pk=rfq.pk)
