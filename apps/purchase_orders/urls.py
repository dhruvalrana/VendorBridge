from django.urls import path
from .views import POListView, PODetailView, POIssueView, POAcknowledgeView, POInvoiceDocumentView

app_name = 'purchase_orders'

urlpatterns = [
    path('', POListView.as_view(), name='list'),
    path('<int:pk>/', PODetailView.as_view(), name='detail'),
    path('<int:pk>/issue/', POIssueView.as_view(), name='issue'),
    path('<int:pk>/acknowledge/', POAcknowledgeView.as_view(), name='acknowledge'),
    path('<int:pk>/document/', POInvoiceDocumentView.as_view(), name='document'),
]
