from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import LoyaltyAccount, LoyaltyTransaction
from .services import (
    calculate_points_discount,
    award_points,
    redeem_points,
)

User = get_user_model()


class LoyaltyTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="rewards@example.com",
            password="TestPassword123!",
        )

        self.account = LoyaltyAccount.objects.create(
            user=self.user,
            points_balance=500,
        )

    def test_points_discount_calculation(self):
        discount = calculate_points_discount(
            self.user,
            100,
            Decimal("100000.00"),
        )

        self.assertEqual(discount, Decimal("1000.00"))

    def test_cannot_redeem_more_than_balance(self):
        with self.assertRaises(ValueError):
            calculate_points_discount(
                self.user,
                600,
                Decimal("100000.00"),
            )

    def test_redemption_limit_enforced(self):
        with self.assertRaises(ValueError):
            calculate_points_discount(
                self.user,
                500,
                Decimal("10000.00"),
            )

    def test_award_points(self):
        award_points(
            self.user,
            Decimal("50000.00"),
            "ORDER-TEST-001",
        )

        self.account.refresh_from_db()

        self.assertEqual(self.account.points_balance, 550)
        self.assertEqual(
            self.account.lifetime_points_earned,
            50,
        )

    def test_awarding_same_order_twice_does_not_duplicate(self):
        award_points(
            self.user,
            Decimal("50000.00"),
            "ORDER-TEST-002",
        )

        award_points(
            self.user,
            Decimal("50000.00"),
            "ORDER-TEST-002",
        )

        self.account.refresh_from_db()

        self.assertEqual(self.account.points_balance, 550)

    def test_redeem_points(self):
        redeem_points(
            self.user,
            100,
            "ORDER-TEST-003",
        )

        self.account.refresh_from_db()

        self.assertEqual(self.account.points_balance, 400)

    def test_redemption_creates_transaction(self):
        redeem_points(
            self.user,
            100,
            "ORDER-TEST-004",
        )

        transaction = LoyaltyTransaction.objects.get(
            idempotency_key="redeemed:ORDER-TEST-004"
        )

        self.assertEqual(transaction.points, -100)

    def test_insufficient_points_rejected(self):
        with self.assertRaises(ValueError):
            redeem_points(
                self.user,
                600,
                "ORDER-TEST-005",
            )