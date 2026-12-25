
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema

from .models import Inventory, StockMovement
from .serializers import (
    InventorySerializer,
    StockMovementSerializer,
    StockAdjustmentSerializer,
)
from accounts.permissions import IsAdmin


class InventoryListView(generics.ListAPIView):
    queryset = Inventory.objects.select_related('product').all()
    serializer_class = InventorySerializer
    permission_classes = [IsAdmin]


class StockMovementListView(generics.ListAPIView):
    queryset = StockMovement.objects.select_related(
        'inventory__product',
        'performed_by'
    ).all().order_by('-created_at')

    serializer_class = StockMovementSerializer
    permission_classes = [IsAdmin]


class StockAdjustmentView(APIView):
    permission_classes = [IsAdmin]

    @extend_schema(
        request=StockAdjustmentSerializer,
        responses={200: InventorySerializer}
    )
    def post(self, request, pk):
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        movement_type = serializer.validated_data['movement_type']
        adjustment_quantity = serializer.validated_data['quantity']
        reason = serializer.validated_data['reason']

        with transaction.atomic():
            inventory = get_object_or_404(
                Inventory.objects.select_for_update(),
                pk=pk
            )

            if movement_type == 'STOCK_IN':
                inventory.quantity += adjustment_quantity

            elif movement_type == 'STOCK_OUT':
                if inventory.available_quantity < adjustment_quantity:
                    return Response(
                        {'error': 'Insufficient available stock.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                inventory.quantity -= adjustment_quantity

            inventory.save()

            StockMovement.objects.create(
                inventory=inventory,
                movement_type=movement_type,
                quantity=adjustment_quantity,
                reason=reason,
                performed_by=request.user
            )

        return Response(
            {
                'message': 'Stock adjusted successfully.',
                'inventory': InventorySerializer(inventory).data
            },
            status=status.HTTP_200_OK
        )
