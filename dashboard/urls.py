from django.urls import path
from .views import (
    DashboardOverviewView,
    LowStockProductsView,
    RecentOrdersView,
    SalesReportView,
    BestSellingView,
    SalesReportCSVView,
)

urlpatterns = [
    path(
        'dashboard/overview/',
        DashboardOverviewView.as_view(),
        name='dashboard-overview'
    ),
    path(
        'dashboard/low-stock/',
        LowStockProductsView.as_view(),
        name='dashboard-low-stock'
    ),
    path(
        'dashboard/recent-orders/',
        RecentOrdersView.as_view(),
        name='dashboard-recent-orders'
    ),
    path(
        'dashboard/sales-report/',
        SalesReportView.as_view(),
        name='dashboard-sales-report'
    ),
    path(
        'dashboard/best-selling/',
        BestSellingView.as_view(),
        name='dashboard-best-selling'
    ),

    path('dashboard/sales-report/csv/', SalesReportCSVView.as_view(), name='sales-report-csv'),
]