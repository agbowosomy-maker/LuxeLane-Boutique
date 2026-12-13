
from datetime import timedelta
import hashlib

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.core.tests.helpers import authenticated_client

User = get_user_model()


class AuthPermissionTests(APITestCase):
    def setUp(self):
        cache.clear()

        # Give each test its own IP to isolate throttling behaviour.
        test_hash = hashlib.sha256(self.id().encode("utf-8")).hexdigest()
        self.client.defaults["REMOTE_ADDR"] = (
            f"10.{int(test_hash[0:2], 16)}."
            f"{int(test_hash[2:4], 16)}."
            f"{int(test_hash[4:6], 16)}"
        )

        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.refresh_url = reverse("token-refresh")
        self.current_user_url = reverse("current-user")
        self.admin_area_url = reverse("admin-area")
        self.customer_area_url = reverse("customer-area")

        self.customer = User.objects.create_user(
            email="cust@example.com",
            password="SecurePass123!",
        )

        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="SecurePass123!",
        )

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

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertTrue(
            User.objects.filter(email="new@example.com").exists()
        )

    def test_register_with_existing_email(self):
        data = {
            "email": "cust@example.com",
            "first_name": "New",
            "last_name": "User",
            "phone_number": "08012345678",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = self.client.post(self.register_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_register_with_weak_password(self):
        data = {
            "email": "weak@example.com",
            "first_name": "Weak",
            "last_name": "User",
            "phone_number": "08012345678",
            "password": "123",
            "password_confirm": "123",
        }

        response = self.client.post(self.register_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_login_with_correct_credentials(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "cust@example.com",
                "password": "SecurePass123!",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_with_incorrect_credentials(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "cust@example.com",
                "password": "WrongPassword!",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_repeated_failed_login_attempts_trigger_protection(self):
        data = {
            "email": "cust@example.com",
            "password": "DefinitelyWrong123!",
        }

        response = None

        for _ in range(6):
            response = self.client.post(self.login_url, data)

            if response.status_code in (
                status.HTTP_429_TOO_MANY_REQUESTS,
                status.HTTP_403_FORBIDDEN,
            ):
                break

        self.assertIsNotNone(response)

        self.assertIn(
            response.status_code,
            (
                status.HTTP_429_TOO_MANY_REQUESTS,
                status.HTTP_403_FORBIDDEN,
            ),
            (
                "Repeated invalid logins should trigger DRF throttling "
                "or the configured account lockout."
            ),
        )

    def test_expired_access_token_cannot_access_protected_endpoint(self):
        token = AccessToken.for_user(self.customer)
        token.set_exp(lifetime=timedelta(seconds=-1))

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(token)}"
        )

        response = self.client.get(self.current_user_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_refresh_token_rotation_returns_new_refresh_token(self):
        original_refresh = RefreshToken.for_user(self.customer)

        response = self.client.post(
            self.refresh_url,
            {"refresh": str(original_refresh)},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.assertNotEqual(
            response.data["refresh"],
            str(original_refresh),
        )

        # The original refresh token must no longer work.
        old_token_reuse = self.client.post(
            self.refresh_url,
            {"refresh": str(original_refresh)},
            format="json",
        )

        self.assertEqual(
            old_token_reuse.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        # The newly issued refresh token should still work.
        new_token_use = self.client.post(
            self.refresh_url,
            {"refresh": response.data["refresh"]},
            format="json",
        )

        self.assertEqual(
            new_token_use.status_code,
            status.HTTP_200_OK,
        )

    def test_blacklisted_refresh_token_cannot_be_reused(self):
        refresh = RefreshToken.for_user(self.customer)
        refresh.blacklist()

        response = self.client.post(
            self.refresh_url,
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_customer_cannot_access_admin_endpoint(self):
        client = authenticated_client(self.customer)

        response = client.get(self.admin_area_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_unauthenticated_user_cannot_access_admin_endpoint(self):
        response = self.client.get(self.admin_area_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_admin_can_access_admin_endpoint(self):
        client = authenticated_client(self.admin)

        response = client.get(self.admin_area_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_unauthenticated_user_rejected_from_customer_area(self):
        response = self.client.get(self.customer_area_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
