from django.contrib import admin
from .models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'action', 'module', 'entity_id')
    list_filter = ('module', 'timestamp')
    search_fields = ('action', 'user__username', 'module')
    ordering = ('-timestamp',)

    # Make the audit logs strictly write-once (read-only in the admin interface)
    def has_add_permission(self, request):
        return False # Cannot manually add via admin

    def has_change_permission(self, request, obj=None):
        return False # Cannot edit existing logs

    def has_delete_permission(self, request, obj=None):
        return False # Cannot delete logs
