import hashlib
import hmac
import json

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from apps.orders.models import Order
from apps.payments.models import Payment

from decimal import Decimal


User = get_user_model()


class PaymentFlowAPITests(APITestCase):

    def setUp(self):
        cache.clear()

        digest = hashlib.sha256(
            self.id().encode("utf-8")
        ).hexdigest()

        self.client.defaults["REMOTE_ADDR"] = (
            f"10.{int(digest[0:2], 16)}."
            f"{int(digest[2:4], 16)}."
            f"{int(digest[4:6], 16)}"
        )

        self.customer = User.objects.create_user(
            email="customer@example.com",
            password="SecurePass123!",
        )

        self.other_customer = User.objects.create_user(
            email="other@example.com",
            password="SecurePass123!",
        )

        self.guest_order = self.make_order(
            email="guest@example.com",
            user=None,
        )

        self.customer_order = self.make_order(
            email=self.customer.email,
            user=self.customer,
        )

        self.other_order = self.make_order(
            email=self.other_customer.email,
            user=self.other_customer,
        )

        self.initialise_url = reverse(
            "payment-initialise"
        )

        self.verify_url = reverse(
            "payment-verify"
        )

    @staticmethod
    def make_order(email, user=None):

        return Order.objects.create(
            user=user,
            email=email,
            first_name="Test",
            last_name="Customer",
            phone="08012345678",
            delivery_method=Order.DeliveryMethod.STANDARD,
            subtotal="123.45",
            total="123.45",
            status=Order.Status.PENDING_PAYMENT,
            payment_status=Order.PaymentStatus.PENDING,
        )

    @patch(
        "apps.payments.views.paystack.initialise_transaction"
    )
    def test_guest_can_initialise_payment_with_matching_email(
        self,
        initialise,
    ):

        def provider_response(payment):
            return {
                "status": True,
                "reference": payment.reference,
                "authorization_url": (
                    "https://checkout.paystack.com/example"
                ),
                "access_code": "access-example",
            }

        initialise.side_effect = provider_response

        response = self.client.post(
            self.initialise_url,
            {
                "order_reference": str(
                    self.guest_order.reference
                ),
                "email": "GUEST@example.com",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            response.data["authorization_url"].startswith(
                "https://"
            )
        )

        payment = Payment.objects.get(
            reference=response.data["reference"]
        )

        self.assertEqual(
            payment.order,
            self.guest_order,
        )

        self.assertEqual(
    payment.amount,
    Decimal(str(self.guest_order.total)),
)

        self.assertEqual(
            payment.status,
            Payment.Status.PENDING,
        )

    def test_guest_cannot_initialise_with_wrong_email(self):

        response = self.client.post(
            self.initialise_url,
            {
                "order_reference": str(
                    self.guest_order.reference
                ),
                "email": "wrong@example.com",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            Payment.objects.filter(
                order=self.guest_order
            ).exists()
        )

    def test_guest_cannot_initialise_account_order(self):

        response = self.client.post(
            self.initialise_url,
            {
                "order_reference": str(
                    self.customer_order.reference
                ),
                "email": self.customer.email,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    @patch(
        "apps.payments.views.paystack.initialise_transaction"
    )
    def test_customer_can_initialise_own_order(
        self,
        initialise,
    ):

        def provider_response(payment):
            return {
                "reference": payment.reference,
                "authorization_url": (
                    "https://checkout.paystack.com/customer"
                ),
                "access_code": "customer-access",
            }

        initialise.side_effect = provider_response

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            self.initialise_url,
            {
                "order_reference": str(
                    self.customer_order.reference
                )
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            Payment.objects.filter(
                order=self.customer_order
            ).exists()
        )

    def test_customer_cannot_initialise_another_customers_order(self):

        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.post(
            self.initialise_url,
            {
                "order_reference": str(
                    self.other_order.reference
                )
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    @patch(
        "apps.payments.views.paystack.verify_transaction"
    )
    def test_verify_calls_paystack_and_marks_payment_and_order_paid(
        self,
        verify,
    ):

        payment = Payment.objects.create(
            order=self.guest_order,
            amount=self.guest_order.total,
            currency="NGN",
            status=Payment.Status.PENDING,
        )

        verify.return_value = {
            "reference": payment.reference,
            "status": "success",
            "currency": "NGN",
            "amount": 12345,
            "domain": "test",
            "id": 987654,
            "channel": "card",
            "gateway_response": "Successful",
        }

        response = self.client.post(
            self.verify_url,
            {"reference": payment.reference},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        verify.assert_called_once_with(
            payment.reference
        )

        payment.refresh_from_db()
        self.guest_order.refresh_from_db()

        self.assertEqual(
            payment.status,
            Payment.Status.SUCCESS,
        )

        self.assertEqual(
            self.guest_order.payment_status,
            Order.PaymentStatus.PAID,
        )

        self.assertEqual(
            response.data["payment_status"],
            "PAID",
        )

    @patch(
        "apps.payments.views.paystack.verify_transaction"
    )
    def test_verify_rejects_amount_mismatch(self, verify):

        payment = Payment.objects.create(
            order=self.guest_order,
            amount=self.guest_order.total,
            status=Payment.Status.PENDING,
        )

        verify.return_value = {
            "reference": payment.reference,
            "status": "success",
            "currency": "NGN",
            "amount": 1,
            "domain": "test",
        }

        response = self.client.post(
            self.verify_url,
            {"reference": payment.reference},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        payment.refresh_from_db()

        self.assertNotEqual(
            payment.status,
            Payment.Status.SUCCESS,
        )

    @patch(
        "apps.payments.views.paystack.verify_transaction"
    )
    def test_duplicate_verification_does_not_call_paystack_again(
        self,
        verify,
    ):

        payment = Payment.objects.create(
            order=self.guest_order,
            amount=self.guest_order.total,
            status=Payment.Status.SUCCESS,
        )

        response = self.client.post(
            self.verify_url,
            {"reference": payment.reference},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        verify.assert_not_called()

    @patch(
        "apps.payments.views.paystack.verify_transaction"
    )
    def test_webhook_rejects_invalid_signature(self, verify):

        payload = json.dumps({
            "event": "charge.success",
            "data": {},
        }).encode()

        response = self.client.generic(
            "POST",
            reverse("paystack-webhook"),
            data=payload,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE="not-a-valid-signature",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        verify.assert_not_called()

    @patch(
        "apps.payments.views.paystack.verify_transaction"
    )
    def test_webhook_accepts_valid_signature_and_processes_payment(
        self,
        verify,
    ):

        payment = Payment.objects.create(
            order=self.guest_order,
            amount=self.guest_order.total,
            status=Payment.Status.PENDING,
        )

        verify.return_value = {
            "reference": payment.reference,
            "status": "success",
            "currency": "NGN",
            "amount": 12345,
            "domain": "test",
            "id": 123,
        }

        payload = json.dumps({
            "event": "charge.success",
            "data": {
                "reference": payment.reference,
            },
        }).encode()

        signature = hmac.new(
            b"test-paystack-secret",
            payload,
            hashlib.sha512,
        ).hexdigest()

        with self.settings(
            PAYSTACK_SECRET_KEY="test-paystack-secret"
        ):

            response = self.client.generic(
                "POST",
                reverse("paystack-webhook"),
                data=payload,
                content_type="application/json",
                HTTP_X_PAYSTACK_SIGNATURE=signature,
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        payment.refresh_from_db()

        self.assertEqual(
            payment.status,
            Payment.Status.SUCCESS,
        )