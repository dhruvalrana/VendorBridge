from django.views.generic import ListView, CreateView, DetailView, UpdateView, View
from django.urls import reverse_lazy
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from core.mixins import RoleRequiredMixin, AuditLogMixin
from .models import Vendor
from .forms import VendorForm

class VendorListView(RoleRequiredMixin, ListView):
    allowed_roles = ['officer', 'manager', 'admin']
    model = Vendor
    template_name = 'vendors/list.html'
    context_object_name = 'vendors'

    def get_queryset(self):
        return Vendor.objects.select_related('category').all().order_by('-id')

class VendorCreateView(RoleRequiredMixin, AuditLogMixin, CreateView):
    allowed_roles = ['officer', 'admin']
    model = Vendor
    form_class = VendorForm
    template_name = 'vendors/create.html'
    audit_module = 'vendors'
    audit_action = 'Vendor Created'
    success_url = reverse_lazy('vendors:list')

class VendorDetailView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin']
    model = Vendor
    template_name = 'vendors/detail.html'
    context_object_name = 'vendor'

class VendorUpdateView(RoleRequiredMixin, AuditLogMixin, UpdateView):
    allowed_roles = ['officer', 'admin']
    model = Vendor
    form_class = VendorForm
    template_name = 'vendors/edit.html'
    audit_module = 'vendors'
    audit_action = 'Vendor Updated'
    
    def get_success_url(self):
        return reverse_lazy('vendors:detail', kwargs={'pk': self.object.pk})

class VendorStatusUpdateView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'admin']

    def post(self, request, pk):
        vendor = get_object_or_404(Vendor, pk=pk)
        status = request.POST.get('status')
        if status in Vendor.Status.values:
            vendor.status = status
            vendor.save()
            
            # Write action to audit log manually since it is not a FormView
            from apps.activity.models import ActivityLog
            ActivityLog.objects.create(
                user=request.user,
                action=f"Updated status of vendor {vendor.company_name} to {status}",
                module="vendors",
                entity_id=vendor.pk,
                entity_repr=str(vendor)
            )
            
            # If HTMX request, we can render the status badge directly
            if request.META.get('HTTP_HX_REQUEST'):
                return render(request, 'vendors/partials/status_badge.html', {'vendor': vendor})
                
            return JsonResponse({'status': 'success', 'vendor_status': vendor.get_status_display()})
        return JsonResponse({'status': 'error', 'message': 'Invalid status'}, status=400)

class VendorSearchView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'manager', 'admin']

    def get(self, request):
        query = request.GET.get('q', '')
        vendors = Vendor.objects.select_related('category').all()
        if query:
            vendors = vendors.filter(
                models.Q(company_name__icontains=query) |
                models.Q(contact_person__icontains=query) |
                models.Q(email__icontains=query) |
                models.Q(gst_number__icontains=query)
            )
        vendors = vendors.order_by('-id')
        return render(request, 'vendors/partials/vendor_rows.html', {'vendors': vendors})
