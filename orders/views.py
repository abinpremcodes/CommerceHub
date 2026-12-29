
from decimal import Decimal


from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import generics

from drf_spectacular.utils import extend_schema

from accounts.permissions import IsCustomer,IsAdmin
from cart.models import Cart
from inventory.models import Inventory, StockMovement

from .models import (
    Coupon,
    Order,
    OrderItem,
    OrderStatusHistory,
)
from .serializers import (
    CheckoutSerializer,
    OrderSerializer,
    OrderStatusUpdateSerializer,
)


class CheckoutView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    @extend_schema(
        request=CheckoutSerializer,
        responses={201: None, 400: None}
    )
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        idempotency_key = data['idempotency_key']
        coupon_code = data.get('coupon_code', '').strip()

        try:
            with transaction.atomic():

                # Check whether this checkout was already completed.
                existing_order = Order.objects.filter(
                    idempotency_key=idempotency_key
                ).first()

                if existing_order:
                    if existing_order.customer != request.user:
                        return Response(
                            {'error': 'Invalid idempotency key.'},
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    return Response(
                        {
                            'message': 'This checkout was already completed.',
                            'order_number': str(existing_order.order_number),
                            'total_amount': existing_order.total_amount,
                        },
                        status=status.HTTP_200_OK
                    )

                # Lock the customer's cart.
                cart = get_object_or_404(
                    Cart.objects.select_for_update(),
                    customer=request.user
                )

                cart_items = list(
                    cart.items.select_related('product').all()
                )

                if not cart_items:
                    return Response(
                        {'error': 'Your cart is empty.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Lock inventory records in a consistent order.
                product_ids = sorted(
                    item.product_id for item in cart_items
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

                # Validate all products and stock before changing anything.
                for item in cart_items:
                    inventory = inventory_map.get(item.product_id)

                    if not item.product.is_active:
                        return Response(
                            {
                                'error': (
                                    f'{item.product.name} is unavailable.'
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    if inventory is None:
                        return Response(
                            {
                                'error': (
                                    f'Inventory not found for '
                                    f'{item.product.name}.'
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    if inventory.available_quantity < item.quantity:
                        return Response(
                            {
                                'error': (
                                    f'Insufficient stock for '
                                    f'{item.product.name}.'
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                # Calculate the subtotal using current database prices.
                subtotal = sum(
                    (
                        item.product.price * item.quantity
                        for item in cart_items
                    ),
                    Decimal('0.00')
                )

                discount = Decimal('0.00')
                coupon = None

                # Revalidate the coupon inside the checkout transaction.
                if coupon_code:
                    coupon = Coupon.objects.select_for_update().filter(
                        code__iexact=coupon_code
                    ).first()

                    if coupon is None or not coupon.is_active:
                        return Response(
                            {'error': 'Invalid coupon code.'},
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    now = timezone.now()

                    if now < coupon.valid_from or now > coupon.valid_until:
                        return Response(
                            {'error': 'This coupon is not currently valid.'},
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    if (
                        coupon.usage_limit is not None
                        and coupon.used_count >= coupon.usage_limit
                    ):
                        return Response(
                            {'error': 'Coupon usage limit reached.'},
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    if subtotal < coupon.minimum_order_amount:
                        return Response(
                            {
                                'error': (
                                    'Cart does not meet the minimum '
                                    'order amount for this coupon.'
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    if coupon.discount_type == Coupon.DiscountType.PERCENTAGE:
                        discount = (
                            subtotal * coupon.discount_value
                            / Decimal('100')
                        )
                    else:
                        discount = min(
                            coupon.discount_value,
                            subtotal
                        )

                    if coupon.maximum_discount_amount is not None:
                        discount = min(
                            discount,
                            coupon.maximum_discount_amount
                        )

                    discount = discount.quantize(Decimal('0.01'))

                total = subtotal - discount

                # Create the order.
                order = Order.objects.create(
                    customer=request.user,
                    subtotal=subtotal,
                    discount_amount=discount,
                    total_amount=total,
                    shipping_address=data['shipping_address'],
                    billing_address=data['billing_address'],
                    coupon_code=coupon.code if coupon else '',
                    idempotency_key=idempotency_key,
                    status=Order.Status.PENDING,
                )

                # Reserve stock and create order-item snapshots.
                for item in cart_items:
                    inventory = inventory_map[item.product_id]

                    inventory.reserved_quantity += item.quantity
                    inventory.save(
                        update_fields=[
                            'reserved_quantity',
                            'updated_at'
                        ]
                    )

                    StockMovement.objects.create(
                        inventory=inventory,
                        movement_type=StockMovement.MovementType.RESERVATION,
                        quantity=item.quantity,
                        reason=f'Reserved for order {order.order_number}',
                        performed_by=request.user
                    )

                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        sku=item.product.sku,
                        quantity=item.quantity,
                        unit_price=item.product.price,
                        line_total=item.product.price * item.quantity,
                    )

                # Record the initial order status.
                OrderStatusHistory.objects.create(
                    order=order,
                    previous_status=None,
                    new_status=Order.Status.PENDING,
                    changed_by=request.user,
                    reason='Order created successfully.'
                )

                # Count coupon usage only after successful order creation.
                if coupon:
                    coupon.used_count += 1
                    coupon.save(update_fields=['used_count'])

                # Empty the cart only after all order operations succeed.
                cart.items.all().delete()

            return Response(
                {
                    'message': 'Order created successfully.',
                    'id': order.id,
                    'order_number': str(order.order_number),
                    'status': order.status,
                    'subtotal': order.subtotal,
                    'discount_amount': order.discount_amount,
                    'total_amount': order.total_amount,
                    'items': [
                        {
                            'product_name': item.product_name,
                            'sku': item.sku,
                            'quantity': item.quantity,
                            'unit_price': item.unit_price,
                            'line_total': item.line_total,
                        }
                        for item in order.items.all()
                    ]
                },
                status=status.HTTP_201_CREATED
            )

        except IntegrityError:
            existing_order = Order.objects.filter(
                idempotency_key=idempotency_key,
                customer=request.user
            ).first()

            if existing_order:
                return Response(
                    {
                        'message': 'This checkout was already completed.',
                        'order_number': str(existing_order.order_number),
                        'total_amount': existing_order.total_amount,
                    },
                    status=status.HTTP_200_OK
                )

            return Response(
                {'error': 'Checkout could not be completed. Please retry.'},
                status=status.HTTP_400_BAD_REQUEST
            )


class CustomerOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def get_queryset(self):
        return (
            Order.objects
            .filter(customer=self.request.user)
            .prefetch_related('items')
            .order_by('-created_at')
        )

class CustomerOrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def get_queryset(self):
        return (
            Order.objects
            .filter(customer=self.request.user)
            .prefetch_related('items')
        )

class AdminOrderStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        request=OrderStatusUpdateSerializer,
        responses={200: OrderSerializer, 400: None}
    )
    def patch(self, request, pk):
        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data['status']
        reason = serializer.validated_data.get('reason', '')

        valid_transitions = {
            Order.Status.PENDING: [
                Order.Status.CONFIRMED,
                Order.Status.CANCELLED,
            ],
            Order.Status.CONFIRMED: [
                Order.Status.PROCESSING,
                Order.Status.CANCELLED,
            ],
            Order.Status.PROCESSING: [
                Order.Status.SHIPPED,
                Order.Status.CANCELLED,
            ],
            Order.Status.SHIPPED: [
                Order.Status.DELIVERED,
            ],
            Order.Status.DELIVERED: [],
            Order.Status.CANCELLED: [],
        }

        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=pk
            )

            previous_status = order.status

            if new_status not in valid_transitions[previous_status]:
                return Response(
                    {
                        'error': (
                            f'Cannot change order from '
                            f'{previous_status} to {new_status}.'
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Release reserved stock when an order is cancelled.
            if new_status == Order.Status.CANCELLED:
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

                for item in order_items:
                    inventory = inventory_map.get(item.product_id)

                    if inventory is None:
                        return Response(
                            {
                                'error': (
                                    f'Inventory not found for '
                                    f'{item.product_name}.'
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    if inventory.reserved_quantity < item.quantity:
                        return Response(
                            {
                                'error': (
                                    f'Invalid reservation for '
                                    f'{item.product_name}.'
                                )
                            },
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    inventory.reserved_quantity -= item.quantity

                    inventory.save(
                        update_fields=[
                            'reserved_quantity',
                            'updated_at'
                        ]
                    )

                    StockMovement.objects.create(
                        inventory=inventory,
                        movement_type=StockMovement.MovementType.RELEASE,
                        quantity=item.quantity,
                        reason=f'Reservation released for order {order.order_number}',
                        performed_by=request.user
                    )

            order.status = new_status
            order.save(update_fields=['status', 'updated_at'])

            OrderStatusHistory.objects.create(
                order=order,
                previous_status=previous_status,
                new_status=new_status,
                changed_by=request.user,
                reason=reason
            )

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_200_OK
        )



def payment_page(request):
    return render(request, 'storefront/payment.html')

