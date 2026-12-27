from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class DashboardPermissionTests(APITestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            username="dashboard_customer",
            email="customer@example.com",
            password="Test@12345",
            role="CUSTOMER"
        )

        self.admin = User.objects.create_user(
            username="dashboard_admin",
            email="admin@example.com",
            password="Test@12345",
            role="ADMIN"
        )

    def test_customer_cannot_access_dashboard_overview(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get('/api/dashboard/overview/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_access_dashboard_overview(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get('/api/dashboard/overview/')

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )