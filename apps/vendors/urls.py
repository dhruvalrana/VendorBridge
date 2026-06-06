from django.urls import path
from .views import (
    VendorListView, VendorCreateView, VendorDetailView,
    VendorUpdateView, VendorStatusUpdateView, VendorSearchView
)

app_name = 'vendors'

urlpatterns = [
    path('', VendorListView.as_view(), name='list'),
    path('create/', VendorCreateView.as_view(), name='create'),
    path('search/', VendorSearchView.as_view(), name='search'),
    path('<int:pk>/', VendorDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', VendorUpdateView.as_view(), name='edit'),
    path('<int:pk>/status/', VendorStatusUpdateView.as_view(), name='status'),
]
