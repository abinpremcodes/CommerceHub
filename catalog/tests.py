from rest_framework.test import APITestCase
from rest_framework import status

from catalog.models import Category, Product
from accounts.models import User


class ProductAPITest(APITestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Test Electronics"
        )

        Product.objects.create(
            category=self.category,
            name="Test Mouse",
            description="Wireless mouse",
            price=599,
            sku="TEST-MOUSE-001",
            is_active=True
        )

        Product.objects.create(
            category=self.category,
            name="Inactive Mouse",
            description="Unavailable mouse",
            price=499,
            sku="TEST-MOUSE-002",
            is_active=False
        )

        self.admin = User.objects.create_user(
            username="testadmin",
            password="Test@12345",
            role="ADMIN"
        )

        self.client.force_authenticate(user=self.admin)

    def test_product_list_returns_only_active_products(self):
        response = self.client.get('/api/products/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['name'],
            'Test Mouse'
        )

    def test_duplicate_product_sku_is_rejected(self):
        data = {
            "category": self.category.id,
            "name": "Another Mouse",
            "description": "Another wireless mouse",
            "price": 799,
            "sku": "TEST-MOUSE-001",
            "is_active": True
        }

        response = self.client.post(
            '/api/products/',
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )