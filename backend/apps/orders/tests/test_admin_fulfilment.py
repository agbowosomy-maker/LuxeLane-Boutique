from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from apps.orders.models import Order, OrderStatusHistory

User = get_user_model()

class AdminFulfilmentAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@example.com", password="pwd")
        self.customer = User.objects.create_user(email="cust@example.com", password="pwd")
        
        self.order = Order.objects.create(
            user=self.customer, email=self.customer.email, first_name="Test", last_name="User",
            phone="123", delivery_method="STANDARD", subtotal=5000, total=5000,
            status=Order.Status.PROCESSING, payment_status=Order.PaymentStatus.PAID
        )
        
        self.list_url = reverse("admin-order-list")
        self.detail_url = reverse("admin-order-detail", kwargs={"reference": self.order.reference})
        self.tracking_url = reverse("admin-order-tracking", kwargs={"reference": self.order.reference})

    def test_admin_can_list_orders(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_customer_cannot_list_all_orders(self):
        self.client.force_authenticate(user=self.customer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unpaid_orders_cannot_be_dispatched(self):
        self.order.payment_status = Order.PaymentStatus.PENDING
        self.order.save()
        
        self.client.force_authenticate(user=self.admin)
        data = {"status": Order.Status.SHIPPED, "tracking_number": "TRK-123"}
        response = self.client.patch(self.tracking_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_tracking_number_required_before_shipping(self):
        self.client.force_authenticate(user=self.admin)
        data = {"status": Order.Status.SHIPPED} # Missing tracking number
        response = self.client.patch(self.tracking_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_transitions_are_rejected(self):
        self.client.force_authenticate(user=self.admin)
        # Attempt to jump straight to DELIVERED from PROCESSING
        data = {"status": Order.Status.DELIVERED}
        response = self.client.patch(self.tracking_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_transitions_do_not_create_duplicate_history(self):
        self.client.force_authenticate(user=self.admin)
        data = {"status": Order.Status.SHIPPED, "tracking_number": "TRK-123"}
        
        # First dispatch
        self.client.patch(self.tracking_url, data)
        history_count = OrderStatusHistory.objects.count()
        
        # Duplicate dispatch
        self.client.patch(self.tracking_url, data)
        self.assertEqual(OrderStatusHistory.objects.count(), history_count)