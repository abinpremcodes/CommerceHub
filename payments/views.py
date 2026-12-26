
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsCustomer
from orders.models import Order, OrderStatusHistory
from inventory.models import Inventory, StockMovement

from .models import Payment
from .serializers import PaymentSerializer, PaymentCallbackSerializer, PaymentInitiateSerializer
from drf_spectacular.utils import extend_schema


class PaymentInitiateView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]


    @extend_schema(
        request=PaymentInitiateSerializer,
        responses={201: PaymentSerializer, 200: PaymentSerializer}
    )

    def post(self, request):
        order_id = request.data.get('order')
        idempotency_key = request.data.get('idempotency_key')

        if not order_id or not idempotency_key:
            return Response(
                {'error': 'Order ID and idempotency key are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=order_id,
                customer=request.user
            )

            existing_payment = Payment.objects.filter(order=order).first()

            if existing_payment:
                return Response(
                    PaymentSerializer(existing_payment).data,
                    status=status.HTTP_200_OK
                )

            if order.status != Order.Status.PENDING:
                return Response(
                    {'error': 'Payment can only be initiated for pending orders.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            payment = Payment.objects.create(
                order=order,
                amount=order.total_amount,
                idempotency_key=idempotency_key
            )

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED
        )


class PaymentCallbackView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    @extend_schema(
        request=PaymentCallbackSerializer,
        responses={200: PaymentSerializer, 400: None}
                    )

    def post(self, request):
        serializer = PaymentCallbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reference = serializer.validated_data['reference']
        payment_status = serializer.validated_data['status']
        transaction_id = serializer.validated_data.get(
            'gateway_transaction_id', ''
        )

        with transaction.atomic():

            payment = get_object_or_404(
                Payment.objects.select_for_update(),
                reference=reference,
                order__customer=request.user
            )

            # Prevent repeated callbacks from processing stock twice.
            if payment.status != Payment.Status.PENDING:
                return Response(
                    PaymentSerializer(payment).data,
                    status=status.HTTP_200_OK
                )

            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=payment.order_id
            )

            if order.status != Order.Status.PENDING:
                return Response(
                    {'error': 'This order can no longer be paid.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            order_items = list(order.items.all())

            product_ids = sorted(
                item.product_id for item in order_items
            )

            inventories = list(
                Inventory.objects.select_for_update()
                .filter(product_id__in=product_ids)
                .order_by('id')
            )

            inventory_map = {
                inventory.product_id: inventory
                for inventory in inventories
            }

            # Verify all reservations before changing any stock.
            for item in order_items:
                inventory = inventory_map.get(item.product_id)

                if (
                    inventory is None
                    or inventory.reserved_quantity < item.quantity
                ):
                    return Response(
                        {'error': 'Inventory reservation is invalid.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                if (
                    payment_status == 'SUCCESS'
                    and inventory.quantity < item.quantity
                ):
                    return Response(
                        {'error': 'Insufficient physical stock.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            for item in order_items:
                inventory = inventory_map[item.product_id]

                inventory.reserved_quantity -= item.quantity

                if payment_status == 'SUCCESS':
                    inventory.quantity -= item.quantity
                    movement_type = StockMovement.MovementType.STOCK_OUT
                    reason = f'Payment completed for order {order.order_number}'
                else:
                    movement_type = StockMovement.MovementType.RELEASE
                    reason = f'Payment failed for order {order.order_number}'

                inventory.save(
                    update_fields=['quantity', 'reserved_quantity', 'updated_at']
                )

                StockMovement.objects.create(
                    inventory=inventory,
                    movement_type=movement_type,
                    quantity=item.quantity,
                    reason=reason,
                    performed_by=request.user
                )

            previous_status = order.status

            if payment_status == 'SUCCESS':
                payment.status = Payment.Status.SUCCESS
                order.status = Order.Status.CONFIRMED
                history_reason = 'Payment successful.'
            else:
                payment.status = Payment.Status.FAILED
                order.status = Order.Status.CANCELLED
                history_reason = 'Payment failed. Stock reservation released.'

            payment.gateway_transaction_id = transaction_id
            payment.save(
                update_fields=[
                    'status',
                    'gateway_transaction_id',
                    'updated_at'
                ]
            )

            order.save(update_fields=['status', 'updated_at'])

            OrderStatusHistory.objects.create(
                order=order,
                previous_status=previous_status,
                new_status=order.status,
                changed_by=request.user,
                reason=history_reason
            )

        return Response(
            {
                'message': 'Payment processed successfully.',
                'payment': PaymentSerializer(payment).data,
                'order_status': order.status
            },
            status=status.HTTP_200_OK
        )


class PaymentHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request):
        payments = Payment.objects.filter(
            order__customer=request.user
        ).select_related('order').order_by('-created_at')

        serializer = PaymentSerializer(payments, many=True)

        return Response(serializer.data)

