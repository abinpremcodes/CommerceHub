
from django.contrib import admin

from .models import (
    Coupon,
    Order,
    OrderItem,
    OrderStatusHistory,
)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'discount_type',
        'discount_value',
        'is_active',
        'valid_from',
        'valid_until',
    )

    list_filter = ('discount_type', 'is_active')

    search_fields = ('code',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

    readonly_fields = (
        'product_name',
        'sku',
        'quantity',
        'unit_price',
        'line_total',
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'customer',
        'status',
        'total_amount',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = ('order_number', 'customer__username')

    inlines = [OrderItemInline]


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'order',
        'previous_status',
        'new_status',
        'changed_by',
        'created_at',
    )

    list_filter = ('new_status', 'created_at')

    search_fields = ('order__order_number', 'changed_by__username')

    readonly_fields = (
        'order',
        'previous_status',
        'new_status',
        'changed_by',
        'reason',
        'created_at',
    )
