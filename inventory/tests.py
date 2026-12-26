from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from catalog.models import Category, Product
from inventory.models import Inventory, StockMovement


class InventoryAPITest(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="inventoryadmin",
            password="Test@12345",
            role="ADMIN"
        )

        self.category = Category.objects.create(
            name="Inventory Test Category"
        )

        self.product = Product.objects.create(
            category=self.category,
            name="Inventory Test Mouse",
            price=599,
            sku="INV-MOUSE-001",
            is_active=True
        )

        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity=5,
            reserved_quantity=0,
            low_stock_threshold=2
        )

        self.client.force_authenticate(user=self.admin)

    def test_stock_out_cannot_exceed_available_quantity(self):

        response = self.client.post(
            f'/api/inventory/{self.inventory.id}/adjust/',
            {
                "movement_type": "STOCK_OUT",
                "quantity": 6,
                "reason": "Testing insufficient stock"
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.inventory.refresh_from_db()

        self.assertEqual(self.inventory.quantity, 5)

        self.assertEqual(
            StockMovement.objects.count(),
            0
        )
