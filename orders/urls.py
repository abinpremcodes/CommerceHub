from django.urls import path
from .views import (
    CheckoutView,
    CustomerOrderListView,
    CustomerOrderDetailView,
    AdminOrderStatusUpdateView,
)

urlpatterns = [
    path('checkout/', CheckoutView.as_view(), name='checkout'),

    path('orders/', CustomerOrderListView.as_view(), name='customer-orders'),

    path('orders/<int:pk>/', CustomerOrderDetailView.as_view(), name='customer-order-detail'),

    path(
        'admin/orders/<int:pk>/status/',
        AdminOrderStatusUpdateView.as_view(),
        name='admin-order-status-update'
    ),
]