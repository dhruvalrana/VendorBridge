from django.views.generic import ListView, CreateView, DetailView, UpdateView, View
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from core.mixins import RoleRequiredMixin, AuditLogMixin
from .models import RFQ, RFQItem
from .forms import RFQForm, RFQItemFormSet

class RFQListView(RoleRequiredMixin, ListView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = RFQ
    template_name = 'rfq/list.html'
    context_object_name = 'rfqs'

    def get_queryset(self):
        user = self.request.user
        if user.is_vendor():
            # Vendors only see RFQs they have been explicitly invited to and are published/active
            if not user.vendor_profile:
                return RFQ.objects.none()
            return RFQ.objects.filter(
                invited_vendors=user.vendor_profile,
                status__in=[RFQ.Status.OPEN, RFQ.Status.UNDER_EVALUATION, RFQ.Status.CLOSED]
            ).distinct().order_by('-id')
        return RFQ.objects.select_related('category', 'created_by').all().order_by('-id')

class RFQCreateView(RoleRequiredMixin, AuditLogMixin, CreateView):
    allowed_roles = ['officer', 'admin']
    model = RFQ
    form_class = RFQForm
    template_name = 'rfq/create.html'
    audit_module = 'rfq'
    audit_action = 'RFQ Created'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['items'] = RFQItemFormSet(self.request.POST)
        else:
            data['items'] = RFQItemFormSet()
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        items = context['items']
        form.instance.created_by = self.request.user
        
        status_action = self.request.POST.get('status_action', 'draft')
        if status_action == 'open':
            form.instance.status = RFQ.Status.OPEN
        
        if items.is_valid():
            self.object = form.save()
            items.instance = self.object
            items.save()
            
            if self.object.status == RFQ.Status.OPEN:
                from apps.activity.models import ActivityLog
                ActivityLog.objects.create(
                    user=self.request.user,
                    action=f"Published RFQ {self.object.rfq_number}",
                    module="rfq",
                    entity_id=self.object.pk,
                    entity_repr=str(self.object)
                )
            
            return super().form_valid(form)
        else:
            return self.render_to_response(self.get_context_data(form=form))

    def get_success_url(self):
        return reverse('rfq:detail', kwargs={'pk': self.object.pk})

class RFQUpdateView(RoleRequiredMixin, AuditLogMixin, UpdateView):
    allowed_roles = ['officer', 'admin']
    model = RFQ
    form_class = RFQForm
    template_name = 'rfq/edit.html'
    audit_module = 'rfq'
    audit_action = 'RFQ Updated'

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['items'] = RFQItemFormSet(self.request.POST, instance=self.object)
        else:
            data['items'] = RFQItemFormSet(instance=self.object)
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        items = context['items']
        
        status_action = self.request.POST.get('status_action')
        if status_action == 'open':
            form.instance.status = RFQ.Status.OPEN
        
        if items.is_valid():
            self.object = form.save()
            items.instance = self.object
            items.save()
            
            if self.object.status == RFQ.Status.OPEN:
                from apps.activity.models import ActivityLog
                ActivityLog.objects.create(
                    user=self.request.user,
                    action=f"Published RFQ {self.object.rfq_number}",
                    module="rfq",
                    entity_id=self.object.pk,
                    entity_repr=str(self.object)
                )
            
            return super().form_valid(form)
        else:
            return self.render_to_response(self.get_context_data(form=form))

    def get_success_url(self):
        return reverse('rfq:detail', kwargs={'pk': self.object.pk})

class RFQDetailView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = RFQ
    template_name = 'rfq/detail.html'
    context_object_name = 'rfq'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Add quotation status check for vendor user
        if user.is_vendor() and user.vendor_profile:
            ctx['vendor_quotation'] = self.object.quotations.filter(vendor=user.vendor_profile).first()
        else:
            ctx['vendor_quotation'] = None
            
        # Add quotations list for comparisons to officers/managers
        if not user.is_vendor():
            ctx['submitted_quotations'] = self.object.quotations.filter(status='submitted')
            
        return ctx

class RFQSendView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'admin']

    def post(self, request, pk):
        rfq = get_object_or_404(RFQ, pk=pk)
        if rfq.status == RFQ.Status.DRAFT:
            rfq.status = RFQ.Status.OPEN
            rfq.save()
            
            # Audit log
            from apps.activity.models import ActivityLog
            ActivityLog.objects.create(
                user=request.user,
                action=f"Published RFQ {rfq.rfq_number}",
                module="rfq",
                entity_id=rfq.pk,
                entity_repr=str(rfq)
            )
            
            messages.success(request, f"RFQ {rfq.rfq_number} has been published and invitations sent.")
        else:
            messages.error(request, "Only draft RFQs can be published.")
            
        return redirect('rfq:detail', pk=rfq.pk)
