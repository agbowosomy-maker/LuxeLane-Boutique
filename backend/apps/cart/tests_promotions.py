from decimal import Decimal
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalog.models import Brand, Category, Product
from apps.cart.models import Cart, CartItem, Coupon
from apps.cart.promotion_services import (
    calculate_coupon_discount,
    validate_coupon,
)

User = get_user_model()


class CouponTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="promotions@example.com",
            password="TestPassword123!",
        )

        self.brand = Brand.objects.create(
            name="Promotion Brand",
            slug="promotion-brand",
            is_active=True,
        )

        self.category = Category.objects.create(
            name="Promotion Category",
            slug="promotion-category",
            is_active=True,
        )

        self.product = Product.objects.create(
            name="Promotion Product",
            slug="promotion-product",
            brand=self.brand,
            category=self.category,
            price=Decimal("100000.00"),
            is_active=True,
        )

        self.cart = Cart.objects.create(user=self.user)

        CartItem.objects.create(
            cart=self.cart,
            product=self.product,
            quantity=1,
        )

    def make_coupon(self, **overrides):
        defaults = {
            "code": "WELCOME10",
            "discount_type": Coupon.DiscountType.PERCENTAGE,
            "discount_value": Decimal("10.00"),
            "minimum_order_amount": Decimal("50000.00"),
            "maximum_discount": Decimal("20000.00"),
            "is_active": True,
            "starts_at": timezone.now() - timedelta(days=1),
            "expires_at": timezone.now() + timedelta(days=7),
        }

        defaults.update(overrides)

        return Coupon.objects.create(**defaults)

    def test_percentage_coupon(self):
        coupon = self.make_coupon()

        discount = calculate_coupon_discount(
            coupon,
            Decimal("100000.00"),
        )

        self.assertEqual(discount, Decimal("10000.00"))

    def test_fixed_coupon(self):
        coupon = self.make_coupon(
            code="FIXED5000",
            discount_type=Coupon.DiscountType.FIXED,
            discount_value=Decimal("5000.00"),
            maximum_discount=None,
        )

        discount = calculate_coupon_discount(
            coupon,
            Decimal("100000.00"),
        )

        self.assertEqual(discount, Decimal("5000.00"))

    def test_percentage_coupon_respects_maximum_discount(self):
        coupon = self.make_coupon(
            discount_value=Decimal("50.00"),
            maximum_discount=Decimal("15000.00"),
        )

        discount = calculate_coupon_discount(
            coupon,
            Decimal("100000.00"),
        )

        self.assertEqual(discount, Decimal("15000.00"))

    def test_coupon_cannot_discount_more_than_subtotal(self):
        coupon = self.make_coupon(
            code="BIGDISCOUNT",
            discount_type=Coupon.DiscountType.FIXED,
            discount_value=Decimal("200000.00"),
            maximum_discount=None,
        )

        discount = calculate_coupon_discount(
            coupon,
            Decimal("100000.00"),
        )

        self.assertEqual(discount, Decimal("100000.00"))

    def test_inactive_coupon_rejected(self):
        coupon = self.make_coupon(is_active=False)

        with self.assertRaises(ValueError):
            validate_coupon(
                coupon,
                Decimal("100000.00"),
                self.user,
            )

    def test_expired_coupon_rejected(self):
        coupon = self.make_coupon(
            expires_at=timezone.now() - timedelta(days=1),
        )

        with self.assertRaises(ValueError):
            validate_coupon(
                coupon,
                Decimal("100000.00"),
                self.user,
            )

    def test_minimum_order_amount_enforced(self):
        coupon = self.make_coupon(
            minimum_order_amount=Decimal("150000.00"),
        )

        with self.assertRaises(ValueError):
            validate_coupon(
                coupon,
                Decimal("100000.00"),
                self.user,
            )

    def test_coupon_usage_limit_enforced(self):
        coupon = self.make_coupon(
            max_uses=5,
            usage_count=5,
        )

        with self.assertRaises(ValueError):
            validate_coupon(
                coupon,
                Decimal("100000.00"),
                self.user,
            )

    def test_coupon_application_endpoint(self):
        coupon = self.make_coupon()

        client = APIClient()
        client.force_authenticate(user=self.user)

        response = client.post(
            "/api/cart/apply-coupon/",
            {"code": coupon.code},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["coupon_code"],
            "WELCOME10",
        )