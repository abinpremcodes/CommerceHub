
from django.urls import path
from .views import (
    InventoryListView,
    StockMovementListView,
    StockAdjustmentView,
)

urlpatterns = [
    path('inventory/', InventoryListView.as_view(), name='inventory-list'),

    path(
        'inventory/movements/',
        StockMovementListView.as_view(),
        name='stock-movement-list'
    ),

    path(
        'inventory/<int:pk>/adjust/',
        StockAdjustmentView.as_view(),
        name='stock-adjustment'
    ),
]
