from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from catalog.models import Category, Product
from inventory.models import Inventory, StockMovement
from orders.models import Order, OrderItem
from payments.models import Payment


class PaymentAPITest(APITestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            username="paymentcustomer",
            password="Test@12345",
            role="CUSTOMER"
        )

        self.category = Category.objects.create(
            name="Payment Test Category"
        )

        self.product = Product.objects.create(
            category=self.category,
            name="Payment Test Mouse",
            price=599,
            sku="PAYMENT-MOUSE-001",
            is_active=True
        )

        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity=5,
            reserved_quantity=2
        )

        self.order = Order.objects.create(
            customer=self.customer,
            status="PENDING",
            subtotal=1198,
            discount_amount=0,
            total_amount=1198,
            shipping_address="Test shipping address",
            billing_address="Test billing address"
        )

        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            product_name=self.product.name,
            sku=self.product.sku,
            quantity=2,
            unit_price=599,
            line_total=1198
        )

        self.payment = Payment.objects.create(
            order=self.order,
            amount=1198
        )

        self.client.force_authenticate(user=self.customer)

    def test_successful_payment_deducts_stock(self):

        response = self.client.post(
            '/api/payments/callback/',
            {
                "reference": str(self.payment.reference),
                "status": "SUCCESS",
                "gateway_transaction_id": "TEST-TXN-001"
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.inventory.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.SUCCESS
        )

        self.assertEqual(
            self.order.status,
            Order.Status.CONFIRMED
        )

        self.assertEqual(self.inventory.quantity, 3)
        self.assertEqual(self.inventory.reserved_quantity, 0)
        self.assertEqual(self.inventory.available_quantity, 3)

        self.assertEqual(StockMovement.objects.count(), 1)



    def test_failed_payment_releases_stock_without_deducting_quantity(self):

        response = self.client.post(
            '/api/payments/callback/',
            {
                "reference": str(self.payment.reference),
                "status": "FAILED",
                "gateway_transaction_id": "TEST-TXN-FAILED-001"
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.inventory.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.FAILED
        )

        self.assertEqual(
            self.order.status,
            Order.Status.CANCELLED
        )

        self.assertEqual(self.inventory.quantity, 5)
        self.assertEqual(self.inventory.reserved_quantity, 0)
        self.assertEqual(self.inventory.available_quantity, 5)

        self.assertEqual(StockMovement.objects.count(), 1)


    def test_duplicate_successful_callback_does_not_deduct_stock_twice(self):

        callback_data = {
            "reference": str(self.payment.reference),
            "status": "SUCCESS",
            "gateway_transaction_id": "TEST-TXN-DUPLICATE-001"
        }

        first_response = self.client.post(
            '/api/payments/callback/',
            callback_data,
            format='json'
        )

        second_response = self.client.post(
            '/api/payments/callback/',
            callback_data,
            format='json'
        )

        self.assertEqual(first_response.status_code, status.HTTP_200_OK)
        self.assertEqual(second_response.status_code, status.HTTP_200_OK)

        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.inventory.refresh_from_db()

        self.assertEqual(self.payment.status, Payment.Status.SUCCESS)
        self.assertEqual(self.order.status, Order.Status.CONFIRMED)

        self.assertEqual(self.inventory.quantity, 3)
        self.assertEqual(self.inventory.reserved_quantity, 0)

        self.assertEqual(StockMovement.objects.count(), 1)



