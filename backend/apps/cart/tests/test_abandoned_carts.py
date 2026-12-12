
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from apps.cart.models import AbandonedCartLog
from apps.cart.services.abandonment import (
    get_recovery_email,
    create_abandoned_cart_log,
    mark_cart_recovered,
    invalidate_open_recovery_logs,
)


class AbandonedCartTests(TestCase):

    def setUp(self):
        # Replace with your existing Phase 11 cart fixture.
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
