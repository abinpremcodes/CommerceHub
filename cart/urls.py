
from django.urls import path

from .views import (
    CartView,
    CartItemDetailView,
    ApplyCouponView,
)

urlpatterns = [
    path('cart/', CartView.as_view(), name='cart'),

    path(
        'cart/items/<int:pk>/',
        CartItemDetailView.as_view(),
        name='cart-item-detail'
    ),

    path(
        'cart/apply-coupon/',
        ApplyCouponView.as_view(),
        name='apply-coupon'
    ),
]
