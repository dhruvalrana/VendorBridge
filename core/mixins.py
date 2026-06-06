from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from apps.activity.models import ActivityLog

class RoleRequiredMixin(LoginRequiredMixin):
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        # Allow superuser to bypass role restriction for debugging/administration
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        # Check if user has an allowed role
        user_role = getattr(request.user, 'role', None)
        if user_role not in self.allowed_roles and not request.user.is_superuser:
            raise PermissionDenied
            
        return super().dispatch(request, *args, **kwargs)

class AuditLogMixin:
    """Auto-log actions when a form is successfully validated"""
    audit_module = ''
    audit_action = ''

    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Grab IP address
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0].strip()
        else:
            ip_address = self.request.META.get('REMOTE_ADDR')

        # Log it
        ActivityLog.objects.create(
            user=self.request.user,
            action=self.audit_action,
            module=self.audit_module,
            entity_id=getattr(self.object, 'pk', None),
            entity_repr=str(self.object),
            ip_address=ip_address
        )
        return response
