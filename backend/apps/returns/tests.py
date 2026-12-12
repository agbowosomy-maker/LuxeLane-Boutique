import json
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse
from django.contrib.auth import get_user_model

from rest_framework.test import APIClient

from apps.orders.models import Order, OrderItem
from apps.returns.models import (
    ReturnRequest,
    ReturnStatusHistory,
)
from apps.returns.services.eligibility import (
    check_return_eligibility,
)


User = get_user_model()


class ReturnTestHelpers:
    """Shared helper methods for creating return test data."""

    def make_customer(self, email="customer@example.com"):
        return User.objects.create_user(
            email=email,
            password="password123",
            first_name="Ada",
        )

    def make_order(
        self,
        user=None,
        payment_status=Order.PaymentStatus.PENDING,
        status=Order.Status.PENDING_PAYMENT,
        delivered_at=None,
    ):
        return Order.objects.create(
            user=user,
            email=(
                user.email if user else "guest@example.com"
            ),
            first_name="Ada",
            last_name="Okafor",
            phone="08012345678",
            delivery_method=Order.DeliveryMethod.STANDARD,
            subtotal=Decimal("50000.00"),
            total=Decimal("50000.00"),
            payment_status=payment_status,
            status=status,
            delivered_at=delivered_at,
        )

    def make_delivered_paid_order(self, user):
        return self.make_order(
            user=user,
            payment_status=Order.PaymentStatus.PAID,
            status=Order.Status.DELIVERED,
            delivered_at=timezone.now() - timedelta(days=3),
        )

    def make_order_item(self, order, quantity=2):
        return OrderItem.objects.create(
            order=order,
            product=None,
            variant=None,
            product_name="Test Boutique Dress",
            brand_name="LuxeLane",
            sku="TEST-DRESS-001",
            variant_description="Medium",
            unit_price_at_purchase=Decimal("25000.00"),
            quantity=quantity,
            line_total=Decimal("25000.00") * quantity,
        )


class ReturnEligibilityTests(ReturnTestHelpers, TestCase):

    def test_unpaid_order_is_not_eligible(self):
        order = self.make_order(
            payment_status=Order.PaymentStatus.PENDING
        )

        eligible, message = check_return_eligibility(order)

        self.assertFalse(eligible)
        self.assertIn("paid", message.lower())

    def test_undelivered_order_is_not_eligible(self):
        order = self.make_order(
            payment_status=Order.PaymentStatus.PAID,
            status=Order.Status.SHIPPED,
        )

        eligible, message = check_return_eligibility(order)

        self.assertFalse(eligible)
        self.assertIn("delivered", message.lower())

    def test_delivered_order_within_window_is_eligible(self):
        order = self.make_order(
            payment_status=Order.PaymentStatus.PAID,
            status=Order.Status.DELIVERED,
            delivered_at=timezone.now() - timedelta(days=3),
        )

        eligible, message = check_return_eligibility(order)

        self.assertTrue(eligible)

    def test_expired_return_window_is_rejected(self):
        order = self.make_order(
            payment_status=Order.PaymentStatus.PAID,
            status=Order.Status.DELIVERED,
            delivered_at=timezone.now() - timedelta(days=20),
        )

        eligible, message = check_return_eligibility(order)

        self.assertFalse(eligible)
        self.assertIn("expired", message.lower())


class ReturnRequestTests(ReturnTestHelpers, TestCase):

    def setUp(self):
        self.client = APIClient()

        self.user = self.make_customer()

        self.order = self.make_delivered_paid_order(
            user=self.user
        )

        self.order_item = self.make_order_item(
            order=self.order,
            quantity=2,
        )

        self.client.force_authenticate(user=self.user)

    def test_customer_can_submit_valid_request(self):
        response = self.client.post(
            reverse("create-return"),
            {
                "order_reference": str(self.order.reference),
                "request_type": "RETURN",
                "reason": "DAMAGED",
                "customer_preference": "REFUND",
                "items": json.dumps([
                    {
                        "order_item": self.order_item.id,
                        "quantity": 1,
                    }
                ]),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            ReturnRequest.objects.filter(
                order=self.order
            ).exists()
        )

    def test_customer_cannot_return_another_customers_order(self):
        another_customer = self.make_customer(
            email="another@example.com"
        )

        another_order = self.make_delivered_paid_order(
            user=another_customer
        )

        response = self.client.post(
            reverse("create-return"),
            {
                "order_reference": str(another_order.reference),
                "request_type": "RETURN",
                "reason": "DAMAGED",
                "items": "[]",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 403)

    def test_quantity_cannot_exceed_original_purchase(self):
        response = self.client.post(
            reverse("create-return"),
            {
                "order_reference": str(self.order.reference),
                "request_type": "RETURN",
                "reason": "DAMAGED",
                "items": json.dumps([
                    {
                        "order_item": self.order_item.id,
                        "quantity": 5,
                    }
                ]),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)

    def test_return_submission_creates_status_history(self):
        response = self.client.post(
            reverse("create-return"),
            {
                "order_reference": str(self.order.reference),
                "request_type": "RETURN",
                "reason": "DAMAGED",
                "items": json.dumps([
                    {
                        "order_item": self.order_item.id,
                        "quantity": 1,
                    }
                ]),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 201)

        request = ReturnRequest.objects.get(
            reference=response.data["reference"]
        )

        self.assertTrue(
            ReturnStatusHistory.objects.filter(
                return_request=request,
                new_status="SUBMITTED",
            ).exists()
        )