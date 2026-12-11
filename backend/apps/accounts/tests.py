from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from rest_framework_simplejwt.tokens import RefreshToken

from apps.loyalty.models import LoyaltyAccount


User = get_user_model()


class RegistrationTests(APITestCase):

    def setUp(self):
        self.url = reverse("register")

        self.data = {
            "email": "customer@example.com",
            "first_name": "Jane",
            "last_name": "Doe",
            "phone_number": "08012345678",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

    def test_customer_can_register(self):

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            User.objects.filter(
                email="customer@example.com"
            ).exists()
        )

    def test_registration_creates_loyalty_account(self):

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(
            email="customer@example.com"
        )

        self.assertTrue(
            LoyaltyAccount.objects.filter(
                user=user
            ).exists()
        )

    def test_registered_password_is_hashed(self):

        self.client.post(
            self.url,
            self.data,
            format="json"
        )

        user = User.objects.get(
            email="customer@example.com"
        )

        self.assertNotEqual(
            user.password,
            self.data["password"]
        )

        self.assertTrue(
            user.check_password(
                self.data["password"]
            )
        )

    def test_registration_always_assigns_customer_role(self):

        self.client.post(
            self.url,
            self.data,
            format="json"
        )

        user = User.objects.get(
            email="customer@example.com"
        )

        self.assertEqual(
            user.role,
            User.Role.CUSTOMER
        )

    def test_duplicate_email_is_rejected(self):

        User.objects.create_user(
            email="customer@example.com",
            password="AnotherPassword123!"
        )

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_password_mismatch_is_rejected(self):

        data = self.data.copy()

        data["password_confirm"] = "DifferentPassword123!"

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_weak_password_is_rejected(self):

        data = self.data.copy()

        data["password"] = "123"
        data["password_confirm"] = "123"

        response = self.client.post(
            self.url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )


class LoginTests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="login@example.com",
            password="StrongPassword123!"
        )

        self.url = reverse("login")

    def test_user_can_login(self):

        response = self.client.post(
            self.url,
            {
                "email": "login@example.com",
                "password": "StrongPassword123!",
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_returns_user_information(self):

        response = self.client.post(
            self.url,
            {
                "email": "login@example.com",
                "password": "StrongPassword123!",
            },
            format="json"
        )

        self.assertEqual(
            response.data["user"]["email"],
            "login@example.com"
        )

    def test_login_returns_role_in_token(self):

        response = self.client.post(
            self.url,
            {
                "email": "login@example.com",
                "password": "StrongPassword123!",
            },
            format="json"
        )

        token = RefreshToken(
            response.data["refresh"]
        )

        self.assertEqual(
            token["role"],
            User.Role.CUSTOMER
        )

    def test_invalid_password_is_rejected(self):

        response = self.client.post(
            self.url,
            {
                "email": "login@example.com",
                "password": "WrongPassword123!",
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_unknown_email_is_rejected(self):

        response = self.client.post(
            self.url,
            {
                "email": "unknown@example.com",
                "password": "StrongPassword123!",
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class TokenRefreshTests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="refresh@example.com",
            password="StrongPassword123!"
        )

        self.refresh = RefreshToken.for_user(
            self.user
        )

    def test_refresh_token_generates_new_access_token(self):

        response = self.client.post(
            reverse("token-refresh"),
            {
                "refresh": str(self.refresh)
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)


class LogoutTests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="logout@example.com",
            password="StrongPassword123!"
        )

        self.refresh = RefreshToken.for_user(
            self.user
        )

        self.client.force_authenticate(
            user=self.user
        )

    def test_user_can_logout(self):

        response = self.client.post(
            reverse("logout"),
            {
                "refresh": str(self.refresh)
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_205_RESET_CONTENT
        )

    def test_logout_blacklists_refresh_token(self):

        refresh_string = str(self.refresh)

        response = self.client.post(
            reverse("logout"),
            {
                "refresh": refresh_string
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_205_RESET_CONTENT
        )

        from rest_framework_simplejwt.exceptions import TokenError

        with self.assertRaises(TokenError):
            RefreshToken(refresh_string)


class PermissionTests(APITestCase):

    def setUp(self):

        self.customer = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!"
        )

        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="StrongPassword123!",
            role=User.Role.ADMIN,
            is_staff=True
        )

    def test_unauthenticated_user_cannot_access_profile(self):

        response = self.client.get(
            reverse("current-user")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_authenticated_user_can_access_profile(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            reverse("current-user")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["email"],
            self.customer.email
        )

    def test_customer_can_access_customer_area(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            reverse("customer-area")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_customer_cannot_access_admin_area(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            reverse("admin-area")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_access_admin_area(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get(
            reverse("admin-area")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_non_staff_admin_role_cannot_access_admin_area(self):

        non_staff_admin = User.objects.create_user(
            email="nonstaff@example.com",
            password="StrongPassword123!",
            role=User.Role.ADMIN,
            is_staff=False
        )

        self.client.force_authenticate(
            user=non_staff_admin
        )

        response = self.client.get(
            reverse("admin-area")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )


class UserModelTests(APITestCase):

    def test_user_can_be_created_with_email(self):

        user = User.objects.create_user(
            email="model@example.com",
            password="SecureTestPassword123"
        )

        self.assertEqual(
            user.email,
            "model@example.com"
        )

    def test_email_is_the_login_identifier(self):

        self.assertEqual(
            User.USERNAME_FIELD,
            "email"
        )

    def test_username_field_is_removed(self):

        self.assertFalse(
            any(
                field.name == "username"
                for field in User._meta.fields
            )
        )

    def test_user_has_default_customer_role(self):

        user = User.objects.create_user(
            email="role@example.com",
            password="SecureTestPassword123"
        )

        self.assertEqual(
            user.role,
            User.Role.CUSTOMER
        )