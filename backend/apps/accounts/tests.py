
from django.test import TestCase
from django.contrib.auth import get_user_model

from .models import LoyaltyAccount


User = get_user_model()


class UserModelTests(TestCase):

    def test_user_can_be_created_with_email(self):
        user = User.objects.create_user(
            email="customer@example.com",
            password="SecureTestPassword123"
        )

        self.assertEqual(
            user.email,
            "customer@example.com"
        )

    def test_email_is_the_login_identifier(self):
        self.assertEqual(
            User.USERNAME_FIELD,
            "email"
        )

    def test_username_field_is_removed(self):
        self.assertFalse(
            any(field.name == "username"
                for field in User._meta.fields)
        )

    def test_user_has_default_customer_role(self):
        user = User.objects.create_user(
            email="customer2@example.com",
            password="SecureTestPassword123"
        )

        self.assertEqual(
            user.role,
            User.Role.CUSTOMER
        )


class LoyaltyAccountTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="loyalty@example.com",
            password="SecureTestPassword123"
        )

    def test_loyalty_account_can_be_created(self):
        account = LoyaltyAccount.objects.create(
            user=self.user
        )

        self.assertEqual(
            account.points_balance,
            0
        )

        self.assertEqual(
            account.tier,
            LoyaltyAccount.Tier.BRONZE
        )

    def test_user_has_one_loyalty_account(self):
        LoyaltyAccount.objects.create(
            user=self.user
        )

        self.assertTrue(
            hasattr(self.user, "loyalty_account")
        )
