from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('vendors/', include('apps.vendors.urls')),
    path('rfq/', include('apps.rfq.urls')),
    path('quotations/', include('apps.quotations.urls')),
    path('approvals/', include('apps.approvals.urls')),
    path('purchase-orders/', include('apps.purchase_orders.urls')),
    path('invoices/', include('apps.invoices.urls')),
    path('activity/', include('apps.activity.urls')),
    path('reports/', include('apps.reports.urls')),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
