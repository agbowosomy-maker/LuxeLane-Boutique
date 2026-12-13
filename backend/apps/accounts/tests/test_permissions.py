from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from apps.core.tests.helpers import authenticated_client

User = get_user_model()


class AuthPermissionTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.admin_area_url = reverse("admin-area")
        self.customer_area_url = reverse("customer-area")

        self.customer = User.objects.create_user(email="cust@example.com", password="SecurePass123!")
        self.admin = User.objects.create_superuser(email="admin@example.com", password="SecurePass123!")

    def test_register_with_valid_details(self):
        data = {
            "email": "new@example.com",
            "first_name": "New",
            "last_name": "User",
            "phone_number": "08012345678",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="new@example.com").exists())

    def test_register_with_existing_email(self):
        data = {
            "email": "cust@example.com",  # Already exists
            "first_name": "New",
            "last_name": "User",
            "phone_number": "08012345678",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_with_weak_password(self):
        data = {
            "email": "weak@example.com",
            "first_name": "Weak",
            "last_name": "User",
            "phone_number": "08012345678",
            "password": "123",  # Too short
            "password_confirm": "123",
        }
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_with_correct_credentials(self):
        data = {"email": "cust@example.com", "password": "SecurePass123!"}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_with_incorrect_credentials(self):
        data = {"email": "cust@example.com", "password": "WrongPassword!"}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_cannot_access_admin_endpoint(self):
        client = authenticated_client(self.customer)
        response = client.get(self.admin_area_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_access_admin_endpoint(self):
        client = authenticated_client(self.admin)
        response = client.get(self.admin_area_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_user_rejected(self):
        response = self.client.get(self.customer_area_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)