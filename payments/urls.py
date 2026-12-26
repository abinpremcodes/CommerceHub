
from django.urls import path

from .views import (
    PaymentInitiateView,
    PaymentCallbackView,
    PaymentHistoryView,
)

urlpatterns = [
    path(
        'payments/initiate/',
        PaymentInitiateView.as_view(),
        name='payment-initiate'
    ),
    path(
        'payments/callback/',
        PaymentCallbackView.as_view(),
        name='payment-callback'
    ),
    path(
        'payments/history/',
        PaymentHistoryView.as_view(),
        name='payment-history'
    ),
]
