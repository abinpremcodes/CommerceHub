
from django.db.models import (
    Sum,
    F,
    ExpressionWrapper,
    IntegerField,
    Count,
)
from django.db.models.functions import TruncDate, TruncMonth

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdmin
from accounts.models import User
from catalog.models import Product
from inventory.models import Inventory
from orders.models import Order, OrderItem
import csv
from django.http import HttpResponse


class DashboardOverviewView(APIView):

    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):

        total_customers = User.objects.filter(
            role="CUSTOMER"
        ).count()

        total_products = Product.objects.count()

        total_orders = Order.objects.count()

        total_revenue = Order.objects.filter(
            status="DELIVERED"
        ).aggregate(
            total=Sum('total_amount')
        )['total'] or 0

        pending_orders = Order.objects.filter(
            status="PENDING"
        ).count()

        cancelled_orders = Order.objects.filter(
            status="CANCELLED"
        ).count()

        return Response({
            "total_customers": total_customers,
            "total_products": total_products,
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "pending_orders": pending_orders,
            "cancelled_orders": cancelled_orders,
        })


class LowStockProductsView(APIView):

    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):

        low_stock_items = Inventory.objects.annotate(
            available_stock=ExpressionWrapper(
                F('quantity') - F('reserved_quantity'),
                output_field=IntegerField()
            )
        ).filter(
            available_stock__lte=F('low_stock_threshold')
        ).select_related('product')

        data = []

        for item in low_stock_items:
            data.append({
                "product_id": item.product.id,
                "product_name": item.product.name,
                "sku": item.product.sku,
                "quantity": item.quantity,
                "reserved_quantity": item.reserved_quantity,
                "available_stock": item.available_stock,
                "low_stock_threshold": item.low_stock_threshold,
            })

        return Response({
            "count": len(data),
            "low_stock_products": data
        })


class RecentOrdersView(APIView):

    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):

        recent_orders = Order.objects.select_related(
            'customer'
        ).order_by('-created_at')[:10]

        data = []

        for order in recent_orders:
            data.append({
                "order_id": order.id,
                "order_number": str(order.order_number),
                "customer": order.customer.username,
                "status": order.status,
                "total_amount": order.total_amount,
                "created_at": order.created_at,
            })

        return Response({
            "count": len(data),
            "recent_orders": data
        })


class SalesReportView(APIView):

    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):

        delivered_orders = Order.objects.filter(
            status="DELIVERED"
        )

        daily_sales = delivered_orders.annotate(
            date=TruncDate('created_at')
        ).values(
            'date'
        ).annotate(
            total_orders=Count('id'),
            total_revenue=Sum('total_amount')
        ).order_by('-date')

        monthly_sales = delivered_orders.annotate(
            month=TruncMonth('created_at')
        ).values(
            'month'
        ).annotate(
            total_orders=Count('id'),
            total_revenue=Sum('total_amount')
        ).order_by('-month')

        return Response({
            "daily_sales": list(daily_sales),
            "monthly_sales": list(monthly_sales),
        })


class BestSellingView(APIView):

    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):

        delivered_items = OrderItem.objects.filter(
            order__status="DELIVERED"
        )

        best_selling_products = delivered_items.values(
            'product_id',
            'product_name',
            'sku'
        ).annotate(
            units_sold=Sum('quantity'),
            total_revenue=Sum('line_total')
        ).order_by('-units_sold')[:10]

        best_selling_categories = delivered_items.values(
            category_name=F('product__category__name')
        ).annotate(
            units_sold=Sum('quantity'),
            total_revenue=Sum('line_total')
        ).order_by('-units_sold')[:10]

        return Response({
            "best_selling_products": list(best_selling_products),
            "best_selling_categories": list(best_selling_categories),
        })



class SalesReportCSVView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        delivered_orders = Order.objects.filter(status="DELIVERED")

        daily_sales = delivered_orders.annotate(
            date=TruncDate('created_at')
        ).values('date').annotate(
            total_orders=Count('id'),
            total_revenue=Sum('total_amount')
        ).order_by('-date')

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="sales_report.csv"'

        writer = csv.writer(response)

        writer.writerow([
            'Date',
            'Total Orders',
            'Total Revenue'
        ])

        for item in daily_sales:
            writer.writerow([
                item['date'],
                item['total_orders'],
                item['total_revenue']
            ])

        return response
