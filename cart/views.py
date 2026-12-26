
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema

from accounts.permissions import IsCustomer
from inventory.models import Inventory

from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer


class CartView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request):
        cart, created = Cart.objects.get_or_create(
            customer=request.user
        )

        serializer = CartSerializer(cart)

        return Response(serializer.data)

    @extend_schema(
        request=CartItemSerializer,
        responses={200: CartSerializer}
    )
    def post(self, request):
        input_serializer = CartItemSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        product = input_serializer.validated_data['product']
        quantity = input_serializer.validated_data.get('quantity', 1)

        if not product.is_active:
            return Response(
                {'error': 'This product is unavailable.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        inventory = Inventory.objects.filter(product=product).first()

        if inventory is None:
            return Response(
                {'error': 'Inventory record not found.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            cart, created = Cart.objects.get_or_create(
                customer=request.user
            )

            cart_item = CartItem.objects.select_for_update().filter(
                cart=cart,
                product=product
            ).first()

            current_quantity = cart_item.quantity if cart_item else 0
            new_quantity = current_quantity + quantity

            if new_quantity > inventory.available_quantity:
                return Response(
                    {'error': 'Requested quantity exceeds available stock.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if cart_item:
                cart_item.quantity = new_quantity
                cart_item.save()
            else:
                CartItem.objects.create(
                    cart=cart,
                    product=product,
                    quantity=quantity
                )

        cart.refresh_from_db()

        return Response(
            CartSerializer(cart).data,
            status=status.HTTP_200_OK
        )


class CartItemDetailView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    @extend_schema(
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'quantity': {
                        'type': 'integer',
                        'minimum': 1
                    }
                },
                'required': ['quantity']
            }
        },
        responses={200: CartItemSerializer}
    )
    def patch(self, request, pk):
        cart = get_object_or_404(
            Cart,
            customer=request.user
        )

        cart_item = get_object_or_404(
            CartItem,
            pk=pk,
            cart=cart
        )

        quantity = serializers.IntegerField(
            min_value=1
        ).run_validation(request.data.get('quantity'))

        if not cart_item.product.is_active:
            return Response(
                {'error': 'This product is unavailable.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        inventory = Inventory.objects.filter(
            product=cart_item.product
        ).first()

        if inventory is None or quantity > inventory.available_quantity:
            return Response(
                {'error': 'Requested quantity exceeds available stock.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = quantity
        cart_item.save()

        return Response(CartItemSerializer(cart_item).data)

    def delete(self, request, pk):
        cart = get_object_or_404(
            Cart,
            customer=request.user
        )

        cart_item = get_object_or_404(
            CartItem,
            pk=pk,
            cart=cart
        )

        cart_item.delete()

        return Response(
            {'message': 'Item removed from cart.'},
            status=status.HTTP_200_OK
        )
