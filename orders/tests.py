from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from catalog.models import Category, Product
from inventory.models import Inventory, StockMovement
from cart.models import Cart, CartItem
from orders.models import Order, OrderStatusHistory


class CheckoutAPITest(APITestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            username="checkoutcustomer",
            password="Test@12345",
            role="CUSTOMER"
        )

        self.category = Category.objects.create(
            name="Checkout Test Category"
        )

        self.product = Product.objects.create(
            category=self.category,
            name="Checkout Test Mouse",
            price=599,
            sku="CHECKOUT-MOUSE-001",
            is_active=True
        )

        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity=5,
            reserved_quantity=0
        )

        self.cart = Cart.objects.create(
            customer=self.customer
        )

        CartItem.objects.create(
            cart=self.cart,
            product=self.product,
            quantity=2
        )

        self.client.force_authenticate(user=self.customer)

    def test_checkout_reserves_stock(self):

        response = self.client.post(
            '/api/checkout/',
            {
                "shipping_address": "Test shipping address",
                "billing_address": "Test billing address",
                "idempotency_key": "checkout-automated-test-001"
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity, 5)
        self.assertEqual(self.inventory.reserved_quantity, 2)
        self.assertEqual(self.inventory.available_quantity, 3)

        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(StockMovement.objects.count(), 1)
        self.assertEqual(OrderStatusHistory.objects.count(), 1)


    def test_duplicate_checkout_does_not_create_another_order(self):

        checkout_data = {
            "shipping_address": "Test shipping address",
            "billing_address": "Test billing address",
            "idempotency_key": "duplicate-checkout-test-001"
        }

        first_response = self.client.post(
            '/api/checkout/',
            checkout_data,
            format='json'
        )

        second_response = self.client.post(
            '/api/checkout/',
            checkout_data,
            format='json'
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(Order.objects.count(), 1)

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.reserved_quantity, 2)

        self.assertEqual(StockMovement.objects.count(), 1)
