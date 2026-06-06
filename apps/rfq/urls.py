from django.urls import path
from .views import RFQListView, RFQCreateView, RFQUpdateView, RFQDetailView, RFQSendView

app_name = 'rfq'

urlpatterns = [
    path('', RFQListView.as_view(), name='list'),
    path('create/', RFQCreateView.as_view(), name='create'),
    path('<int:pk>/', RFQDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', RFQUpdateView.as_view(), name='edit'),
    path('<int:pk>/send/', RFQSendView.as_view(), name='send'),
]
