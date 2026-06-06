from django.urls import path
from .views import ApprovalListView, ApprovalDetailView, ApprovalActionView

app_name = 'approvals'

urlpatterns = [
    path('', ApprovalListView.as_view(), name='list'),
    path('<int:pk>/', ApprovalDetailView.as_view(), name='detail'),
    path('<int:pk>/action/', ApprovalActionView.as_view(), name='action'),
]
