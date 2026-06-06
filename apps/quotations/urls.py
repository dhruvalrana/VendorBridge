from django.urls import path
from .views import QuotationSubmitView, QuotationCompareView, QuotationSelectView

app_name = 'quotations'

urlpatterns = [
    path('submit/<int:rfq_pk>/', QuotationSubmitView.as_view(), name='submit_quotation'),
    path('compare/<int:rfq_pk>/', QuotationCompareView.as_view(), name='compare_quotations'),
    path('<int:pk>/select/', QuotationSelectView.as_view(), name='select_quotation'),
]
