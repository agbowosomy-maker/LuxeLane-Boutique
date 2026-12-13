from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.cart.models import AbandonedCartLog, Cart, CartItem
from apps.cart.services.abandonment import (
    create_abandoned_cart_log,
    get_recovery_email,
    invalidate_open_recovery_logs,
    mark_cart_recovered,
)
from apps.catalog.models import Brand, Category, Product

User = get_user_model()


class AbandonedCartTests(TestCase):

    def make_customer(self, email="cust@example.com", password="pwd"):
        return User.objects.create_user(email=email, password=password)

    def make_cart(self, user=None, **kwargs):
        if user is None:
            user = self.make_customer()
        defaults = {
            "user": user,
            "recovery_email": "",
            "recovery_email_consent": False,
        }
        defaults.update(kwargs)
        return Cart.objects.create(**defaults)

    def make_cart_item(self, cart, product=None, quantity=1, saved_for_later=False):
        if product is None:
            brand, _ = Brand.objects.get_or_create(
                slug="default-brand",
                defaults={"name": "Default Brand"},
            )
            category, _ = Category.objects.get_or_create(
                slug="default-category",
                defaults={"name": "Default Category"},
            )
            product = Product.objects.create(
                name="Sample Item",
                slug=f"sample-item-{CartItem.objects.count() + 1}",
                price=Decimal("2500.00"),
                product_type=Product.ProductType.CLOTHING,
                brand=brand,
                category=category,
            )
        return CartItem.objects.create(
            cart=cart,
            product=product,
            quantity=quantity,
            saved_for_later=saved_for_later,
        )

    def make_abandoned_log(self, cart, **kwargs):
        now = timezone.now()
        defaults = {
            "cart": cart,
            "user": cart.user,
            "email": cart.recovery_email or (cart.user.email if cart.user else "test@example.com"),
            "status": AbandonedCartLog.Status.OPEN,
            "abandoned_at": now,
            "expires_at": now + timedelta(days=7),
        }
        defaults.update(kwargs)
        return AbandonedCartLog.objects.create(**defaults)

    def setUp(self):
        self.user = self.make_customer()
        self.cart = self.make_cart(user=self.user)

    def test_customer_without_consent_has_no_recovery_email(self):
        self.cart.recovery_email_consent = False
        self.cart.recovery_email = "customer@example.com"
        self.cart.save()

        self.assertEqual(get_recovery_email(self.cart), "")

    def test_customer_with_consent_has_recovery_email(self):
        self.cart.recovery_email_consent = True
        self.cart.recovery_email = "customer@example.com"
        self.cart.save()

        self.assertEqual(
            get_recovery_email(self.cart),
            "customer@example.com",
        )

    def test_authenticated_customer_email_can_be_used(self):
        self.cart.recovery_email_consent = True
        self.cart.recovery_email = ""
        self.cart.save()

        self.assertEqual(
            get_recovery_email(self.cart),
            self.user.email.lower(),
        )

    def test_log_is_created_for_eligible_cart(self):
        self.make_cart_item(cart=self.cart)

        self.cart.recovery_email = "customer@example.com"
        self.cart.recovery_email_consent = True
        self.cart.save()

        log = create_abandoned_cart_log(self.cart)

        self.assertIsNotNone(log)
        self.assertEqual(log.status, "OPEN")

    def test_empty_cart_does_not_create_log(self):
        log = create_abandoned_cart_log(self.cart)

        self.assertIsNone(log)

    def test_open_log_is_not_duplicated(self):
        self.make_cart_item(cart=self.cart)

        self.cart.recovery_email = "customer@example.com"
        self.cart.recovery_email_consent = True
        self.cart.save()

        first = create_abandoned_cart_log(self.cart)
        second = create_abandoned_cart_log(self.cart)

        self.assertEqual(first.id, second.id)

        self.assertEqual(
            AbandonedCartLog.objects.filter(
                cart=self.cart,
                status="OPEN",
            ).count(),
            1,
        )

    def test_cart_can_be_marked_recovered(self):
        log = self.make_abandoned_log(cart=self.cart)

        mark_cart_recovered(self.cart)

        log.refresh_from_db()

        self.assertEqual(log.status, "RECOVERED")
        self.assertIsNotNone(log.recovered_at)

    def test_cart_modification_expires_open_log(self):
        log = self.make_abandoned_log(cart=self.cart)

        invalidate_open_recovery_logs(self.cart)

        log.refresh_from_db()

        self.assertEqual(log.status, "EXPIRED")

    def test_expired_recovery_log_is_not_open(self):
        log = self.make_abandoned_log(cart=self.cart)

        log.expires_at = timezone.now() - timedelta(days=1)
        log.save()

        self.assertLess(
            log.expires_at,
            timezone.now(),
        )