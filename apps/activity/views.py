from django.views.generic import ListView, View
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from core.mixins import RoleRequiredMixin
from .models import Notification, ActivityLog

class NotificationListView(RoleRequiredMixin, ListView):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']
    model = Notification
    template_name = 'activity/notifications.html'
    context_object_name = 'notifications'

    def get_queryset(self):
        return self.request.user.notifications.all().order_by('-created_at')

class MarkNotificationReadView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']

    def post(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
        notification.is_read = True
        notification.save()

        # If HTMX request, return empty response to remove from view or update UI
        if request.META.get('HTTP_HX_REQUEST'):
            return HttpResponse("", status=200)

        if notification.related_url:
            return redirect(notification.related_url)
        return redirect('activity:notifications')

class MarkAllNotificationsReadView(RoleRequiredMixin, View):
    allowed_roles = ['officer', 'manager', 'admin', 'vendor']

    def post(self, request):
        request.user.notifications.filter(is_read=False).update(is_read=True)
        return redirect('activity:notifications')

class ActivityLogListView(RoleRequiredMixin, ListView):
    allowed_roles = ['admin', 'officer']
    model = ActivityLog
    template_name = 'activity/audit_logs.html'
    context_object_name = 'logs'

    def get_queryset(self):
        qs = ActivityLog.objects.select_related('user').all().order_by('-timestamp')
        module = self.request.GET.get('module', 'all').lower()
        if module != 'all':
            if module == 'rfq':
                qs = qs.filter(module='rfq')
            elif module == 'approvals':
                qs = qs.filter(module='approvals')
            elif module == 'invoices':
                qs = qs.filter(module='invoices')
            elif module == 'vendors':
                qs = qs.filter(module='vendors')
        return qs
