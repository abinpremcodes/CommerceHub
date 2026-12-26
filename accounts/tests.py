from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User


class RegistrationAPITest(APITestCase):

    def test_new_user_registers_as_customer(self):

        data = {
            "username": "newtestuser",
            "email": "newtest@example.com",
            "password": "Test@12345",
            "role": "SUPER_ADMIN"
        }

        response = self.client.post(
            '/api/auth/register/',
            data,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(username="newtestuser")

        self.assertEqual(user.role, "CUSTOMER")
