from django.urls import path
from .views import (
    InvoiceListView, InvoiceDetailView, InvoiceCreateView,
    InvoiceSubmitView, InvoicePrintView, InvoicePDFView,
    InvoiceMarkPaidView, InvoiceSendEmailView
)

app_name = 'invoices'

urlpatterns = [
    path('', InvoiceListView.as_view(), name='list'),
    path('create/<int:po_pk>/', InvoiceCreateView.as_view(), name='create'),
    path('<int:pk>/', InvoiceDetailView.as_view(), name='detail'),
    path('<int:pk>/submit/', InvoiceSubmitView.as_view(), name='submit'),
    path('<int:pk>/print/', InvoicePrintView.as_view(), name='print'),
    path('<int:pk>/pdf/', InvoicePDFView.as_view(), name='pdf'),
    path('<int:pk>/mark-paid/', InvoiceMarkPaidView.as_view(), name='mark_paid'),
    path('<int:pk>/send-email/', InvoiceSendEmailView.as_view(), name='send_email'),
]
