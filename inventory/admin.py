from django.contrib import admin
from .models import Inventory, StockMovement


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = (
        'product',
        'quantity',
        'reserved_quantity',
        'available_quantity',
        'updated_at',
    )
    search_fields = ('product__name',)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        'inventory',
        'movement_type',
        'quantity',
        'performed_by',
        'created_at',
    )
    list_filter = ('movement_type', 'created_at')
    search_fields = ('inventory__product__name', 'reason')
    readonly_fields = ('created_at',)