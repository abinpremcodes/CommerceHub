
from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):

    order_number = serializers.UUIDField(
        source='order.order_number',
        read_only=True
    )

    class Meta:
        model = Payment
        fields = [
            'id',
            'order',
            'order_number',
            'reference',
            'amount',
            'status',
            'provider',
            'gateway_transaction_id',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'reference',
            'amount',
            'status',
            'provider',
            'gateway_transaction_id',
            'created_at',
            'updated_at',
        ]


class PaymentCallbackSerializer(serializers.Serializer):
    reference = serializers.UUIDField()

    status = serializers.ChoiceField(
        choices=['SUCCESS', 'FAILED']
    )

    gateway_transaction_id = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )


class PaymentInitiateSerializer(serializers.Serializer):
    order = serializers.IntegerField()
    idempotency_key = serializers.CharField(max_length=100)
