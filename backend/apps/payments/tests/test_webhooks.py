
import json
import hmac
import hashlib

from unittest.mock import patch

from django.conf import settings
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from apps.orders.models import Order
from apps.payments.models import Payment


class PaymentWebhookTests(APITestCase):

    def setUp(self):
        self.order = Order.objects.create(
            email="cust@example.com",
            first_name="T",
            last_name="U",
            phone="123",
            delivery_method="STANDARD",
            subtotal=10000,
            total=10000,
            status=Order.Status.PENDING_PAYMENT,
            payment_status=Order.PaymentStatus.PENDING,
        )

        self.payment = Payment.objects.create(
            order=self.order,
            amount=10000,
            reference="TEST-REF-123",
            status=Payment.Status.PENDING,
        )

        self.webhook_url = reverse("paystack-webhook")

    def _generate_valid_signature(self, payload):
        secret = settings.PAYSTACK_SECRET_KEY.encode("utf-8")

        return hmac.new(
            secret,
            payload,
            hashlib.sha512,
        ).hexdigest()

    @patch("apps.payments.services.paystack.verify_transaction")
    def test_valid_webhook_fulfils_payment(self, mock_verify):
        mock_verify.return_value = {
            "status": "success",
            "reference": "TEST-REF-123",
            "amount": 1000000,
            "currency": "NGN",
            "domain": "test",
        }

        payload = json.dumps({
            "event": "charge.success",
            "data": {
                "reference": "TEST-REF-123",
            },
        }).encode("utf-8")

        signature = self._generate_valid_signature(payload)

        response = self.client.post(
            self.webhook_url,
            data=payload,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE=signature,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.payment.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.SUCCESS,
        )

    def test_invalid_webhook_signature_rejected(self):
        payload = json.dumps({
            "event": "charge.success",
            "data": {
                "reference": "TEST-REF-123",
            },
        }).encode("utf-8")

        response = self.client.post(
            self.webhook_url,
            data=payload,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE="invalid_signature",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    @patch("apps.payments.services.paystack.verify_transaction")
    def test_duplicate_webhook_does_not_fulfil_twice(self, mock_verify):
        mock_verify.return_value = {
            "status": "success",
            "reference": "TEST-REF-123",
            "amount": 1000000,
            "currency": "NGN",
            "domain": "test",
        }

        payload = json.dumps({
            "event": "charge.success",
            "data": {
                "reference": "TEST-REF-123",
            },
        }).encode("utf-8")

        signature = self._generate_valid_signature(payload)

        # First webhook request.
        first_response = self.client.post(
            self.webhook_url,
            data=payload,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE=signature,
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        self.payment.refresh_from_db()
        self.order.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.SUCCESS,
        )

        self.assertEqual(
            self.order.payment_status,
            Order.PaymentStatus.PAID,
        )

        # Second request simulates a Paystack retry.
        second_response = self.client.post(
            self.webhook_url,
            data=payload,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE=signature,
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK,
        )

        # The transaction should only be verified once.
        mock_verify.assert_called_once_with("TEST-REF-123")

        self.payment.refresh_from_db()
        self.order.refresh_from_db()

        self.assertEqual(
            self.payment.status,
            Payment.Status.SUCCESS,
        )

        self.assertEqual(
            self.order.payment_status,
            Order.PaymentStatus.PAID,
        )

        self.assertEqual(
            Payment.objects.filter(order=self.order).count(),
            1,
        )
