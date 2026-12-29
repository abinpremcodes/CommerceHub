from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # Customer Homepage
    path('', include('storefront.urls')),

    # Admin
    path('admin/', admin.site.urls),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # Authentication
    path('api/auth/', include('accounts.urls')),

    # Catalog
    path('api/', include('catalog.urls')),

    # Inventory
    path('api/', include('inventory.urls')),

    # Cart
    path('api/', include('cart.urls')),

    # Orders
    path('api/', include('orders.urls')),

    # Payments
    path('api/', include('payments.urls')),

    # Dashboard
    path('api/', include('dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )