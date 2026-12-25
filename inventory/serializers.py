
from rest_framework import serializers
from .models import Inventory, StockMovement


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    available_quantity = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Inventory
        fields = [
            'id',
            'product',
            'product_name',
            'quantity',
            'reserved_quantity',
            'available_quantity',
            'low_stock_threshold',
            'is_low_stock',
            'updated_at',
        ]

        read_only_fields = [
            'reserved_quantity',
            'updated_at',
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    performed_by_username = serializers.CharField(
        source='performed_by.username',
        read_only=True
    )

    class Meta:
        model = StockMovement
        fields = '__all__'
        read_only_fields = [
            'id',
            'inventory',
            'movement_type',
            'quantity',
            'reason',
            'performed_by',
            'created_at',
        ]


class StockAdjustmentSerializer(serializers.Serializer):
    movement_type = serializers.ChoiceField(
        choices=[
            ('STOCK_IN', 'Stock In'),
            ('STOCK_OUT', 'Stock Out'),
        ]
    )

    quantity = serializers.IntegerField(min_value=1)
    reason = serializers.CharField()
