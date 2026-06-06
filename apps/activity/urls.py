from django.urls import path
from .views import (
    NotificationListView, MarkNotificationReadView,
    MarkAllNotificationsReadView, ActivityLogListView
)

app_name = 'activity'

urlpatterns = [
    path('notifications/', NotificationListView.as_view(), name='notifications'),
    path('notifications/<int:pk>/read/', MarkNotificationReadView.as_view(), name='mark_read'),
    path('notifications/read-all/', MarkAllNotificationsReadView.as_view(), name='mark_all_read'),
    path('audit-logs/', ActivityLogListView.as_view(), name='audit_logs'),
]
