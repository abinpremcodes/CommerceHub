
from django.shortcuts import render, get_object_or_404
from catalog.models import Product


def home(request):
    products = Product.objects.filter(
        is_active=True
    ).order_by('-created_at')

    return render(request, 'storefront/home.html', {
        'products': products,
    })


def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    return render(request, 'storefront/product_detail.html', {
        'product': product,
    })


def login_page(request):
    return render(request, 'storefront/login.html')


def register_page(request):
    return render(request, 'storefront/register.html')


def cart_page(request):
    return render(request, 'storefront/cart.html')



def checkout_page(request):
    return render(request, 'storefront/checkout.html')

def payment_page(request):
    return render(request, 'storefront/payment.html')


def order_history_page(request):
    return render(request, 'storefront/order_history.html')

def admin_dashboard_page(request):
    return render(request, 'storefront/admin_dashboard.html')
