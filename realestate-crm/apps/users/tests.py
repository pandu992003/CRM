from rest_framework.test import APITestCase
from rest_framework import status

from apps.users.models import User


class UserAPITests(APITestCase):
    def test_register_cannot_create_admin_without_admin_auth(self):
        payload = {
            "username": "newadmin",
            "email": "newadmin@example.com",
            "password": "StrongPass123!",
            "role": User.Roles.ADMIN,
        }
        response = self.client.post("/api/register/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
