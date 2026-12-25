from django.contrib import admin
from .models import Coupon
from .models import Order, OrderItem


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
