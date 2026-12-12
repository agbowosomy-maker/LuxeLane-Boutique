from unittest.mock import patch
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from decimal import Decimal
from apps.orders.models import Order
from apps.payments.models import Payment, PaymentRefund

User = get_user_model()

class AdminRefundAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@example.com", password="pwd")
        self.customer = User.objects.create_user(email="cust@example.com", password="pwd")
        
        # Create a paid order
        self.order = Order.objects.create(
            user=self.customer, email=self.customer.email, first_name="Test", last_name="User",
            phone="123", delivery_method="STANDARD", subtotal=10000, total=10000,
            status=Order.Status.PROCESSING, payment_status=Order.PaymentStatus.PAID
        )
        self.payment = Payment.objects.create(
            order=self.order, amount=10000, status=Payment.Status.SUCCESS,
            provider="PAYSTACK", reference="TEST-REF-123"
        )
        
        self.refund_url = reverse("admin-order-refund", kwargs={"reference": self.order.reference})
        self.history_url = reverse("admin-order-refund-history", kwargs={"reference": self.order.reference})

    @patch("apps.payments.services.paystack.refund_transaction")
    def test_admin_can_request_partial_refund(self, mock_refund):
        mock_refund.return_value = {"id": "refund_123", "status": "processed"}
        self.client.force_authenticate(user=self.admin)
        
        data = {"amount": "2500.00", "reason": "Item damaged"}
        response = self.client.post(self.refund_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(PaymentRefund.objects.count(), 1)
        
        refund = PaymentRefund.objects.first()
        self.assertEqual(refund.amount, Decimal("2500.00"))
        self.assertEqual(refund.status, PaymentRefund.Status.SUCCESS)

    def test_customer_cannot_request_refund(self):
        self.client.force_authenticate(user=self.customer)
        response = self.client.post(self.refund_url, {"amount": "100", "reason": "test"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unpaid_order_refund_rejected(self):
        self.order.payment_status = Order.PaymentStatus.PENDING
        self.order.save()
        
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(self.refund_url, {"amount": "100", "reason": "test"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_refund_exceeds_remaining_balance(self):
        self.client.force_authenticate(user=self.admin)
        # Try to refund 15000 on a 10000 order
        response = self.client.post(self.refund_url, {"amount": "15000.00", "reason": "Too much"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_zero_or_negative_refund_rejected(self):
        self.client.force_authenticate(user=self.admin)
        for amount in ["0", "-100"]:
            response = self.client.post(self.refund_url, {"amount": amount, "reason": "test"})
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)