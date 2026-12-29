
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='storefront_home'),

    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),

    path(
        'login/',
        views.login_page,
        name='login_page'
    ),

    path(
        'register/',
        views.register_page,
        name='register_page'
    ),

    path(
        'cart/',
        views.cart_page,
        name='cart_page'
    ),


    path('checkout/', views.checkout_page, name='checkout_page'),

    path('payment/', views.payment_page, name='payment_page'),


    path(
    'orders/',
    views.order_history_page,
    name='order_history_page'),
                             


    path(
    'admin-dashboard/',
    views.admin_dashboard_page,
    name='admin_dashboard'),


]
