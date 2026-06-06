from django.views.generic import ListView, DetailView, View
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from core.mixins import RoleRequiredMixin
from .models import ApprovalRequest
from .services import process_approval

class ApprovalListView(RoleRequiredMixin, ListView):
    allowed_roles = ['officer', 'manager', 'admin']
    model = ApprovalRequest
    template_name = 'approvals/list.html'
    context_object_name = 'approvals'

    def get_queryset(self):
        user = self.request.user
        if user.is_manager():
            # Managers see requests assigned to them
            return ApprovalRequest.objects.filter(assigned_to=user).select_related('quotation__rfq', 'quotation__vendor', 'requested_by').order_by('-requested_at')
        # Officers and Admins see all requests
        return ApprovalRequest.objects.select_related('quotation__rfq', 'quotation__vendor', 'requested_by', 'assigned_to').all().order_by('-requested_at')

class ApprovalDetailView(RoleRequiredMixin, DetailView):
    allowed_roles = ['officer', 'manager', 'admin']
    model = ApprovalRequest
    template_name = 'approvals/detail.html'
    context_object_name = 'approval'

class ApprovalActionView(RoleRequiredMixin, View):
    allowed_roles = ['manager', 'admin']

    def post(self, request, pk):
        approval = get_object_or_404(ApprovalRequest, pk=pk)
        action = request.POST.get('action')  # 'approved' or 'rejected'
        remarks = request.POST.get('remarks', '')

        if action not in ['approved', 'rejected']:
            messages.error(request, "Invalid approval action. Must be 'approved' or 'rejected'.")
            return redirect('approvals:detail', pk=approval.pk)

        # Call service to process status and auto-create PO
        process_approval(approval, action, remarks, request.user)
        
        messages.success(request, f"Request has been successfully {action}.")
        return redirect('approvals:list')
