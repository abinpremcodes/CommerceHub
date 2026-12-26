from rest_framework import serializers
from .models import Order, OrderItem


class CheckoutSerializer(serializers.Serializer):
    shipping_address = serializers.CharField()
    billing_address = serializers.CharField()
    coupon_code = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True
    )
    idempotency_key = serializers.CharField(max_length=100)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'product_name',
            'sku',
            'quantity',
            'unit_price',
            'line_total',
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'status',
            'subtotal',
            'discount_amount',
            'total_amount',
            'shipping_address',
            'billing_address',
            'coupon_code',
            'items',
            'created_at',
            'updated_at',
        ]


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            'CONFIRMED',
            'PROCESSING',
            'SHIPPED',
            'DELIVERED',
            'CANCELLED',
        ]
    )

    reason = serializers.CharField(
        required=False,
        allow_blank=True
    )