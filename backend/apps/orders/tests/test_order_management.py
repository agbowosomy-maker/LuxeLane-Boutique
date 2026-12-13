
import hashlib
import uuid

from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.cache import cache

from rest_framework.test import APITestCase
from rest_framework import status

from apps.orders.models import Order, OrderStatusHistory

User = get_user_model()


class OrderManagementAPITests(APITestCase):

    def setUp(self):
        # Reset cached throttle counters before each test.
        cache.clear()

        # Give each test a separate IP address.
        # Requests within the same test still share that IP.
        test_hash = hashlib.sha256(
            self.id().encode("utf-8")
        ).hexdigest()

        self.client.defaults["REMOTE_ADDR"] = (
            f"10.{int(test_hash[0:2], 16)}."
            f"{int(test_hash[2:4], 16)}."
            f"{int(test_hash[4:6], 16)}"
        )

        # 1. Create users
        self.customer = User.objects.create_user(
            email="customer@example.com",
            password="password123",
            first_name="Ada",
        )

        self.other_customer = User.objects.create_user(
            email="other@example.com",
            password="password123",
            first_name="Bob",
        )

        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="password123",
        )

        # 2. Create account orders
        self.order1 = Order.objects.create(
            user=self.customer,
            email=self.customer.email,
            first_name=self.customer.first_name,
            last_name="Okafor",
            phone="08012345678",
            delivery_method=Order.DeliveryMethod.STANDARD,
            subtotal=1000,
            total=1000,
            payment_status=Order.PaymentStatus.PAID,
            status=Order.Status.PROCESSING,
        )

        self.order2 = Order.objects.create(
            user=self.other_customer,
            email=self.other_customer.email,
            first_name=self.other_customer.first_name,
            last_name="Smith",
            phone="08087654321",
            delivery_method=Order.DeliveryMethod.STANDARD,
            subtotal=2000,
            total=2000,
            payment_status=Order.PaymentStatus.PAID,
            status=Order.Status.PROCESSING,
        )

        # 3. Create guest order
        self.guest_order = Order.objects.create(
            user=None,
            email="guest@example.com",
            first_name="Guest",
            last_name="User",
            phone="08000000000",
            delivery_method=Order.DeliveryMethod.STANDARD,
            subtotal=3000,
            total=3000,
            payment_status=Order.PaymentStatus.PENDING,
            status=Order.Status.PENDING_PAYMENT,
        )

        # 4. URLs
        self.list_url = reverse("customer-order-list")

        self.detail_url = reverse(
            "customer-order-detail",
            kwargs={"reference": self.order1.reference},
        )

        self.other_detail_url = reverse(
            "customer-order-detail",
            kwargs={"reference": self.order2.reference},
        )

        self.guest_lookup_url = reverse("guest-order-lookup")

        self.admin_tracking_url = reverse(
            "admin-order-tracking",
            kwargs={"reference": self.order1.reference},
        )

    # ---------------------------------------------------------
    # CUSTOMER AUTHENTICATED TESTS
    # ---------------------------------------------------------

    def test_authenticated_customer_lists_orders(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data["results"]), 1)

        self.assertEqual(
            response.data["results"][0]["reference"],
            str(self.order1.reference),
        )

    def test_customer_requests_own_order(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["reference"],
            str(self.order1.reference),
        )

    def test_customer_requests_another_users_order(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.other_detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_unauthenticated_user_requests_account_history(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    # ---------------------------------------------------------
    # GUEST LOOKUP TESTS
    # ---------------------------------------------------------

    def test_guest_submits_valid_reference_and_email(self):
        data = {
            "reference": str(self.guest_order.reference),
            "email": "guest@example.com",
        }

        response = self.client.post(self.guest_lookup_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["order"]["reference"],
            str(self.guest_order.reference),
        )

    def test_guest_submits_incorrect_email(self):
        data = {
            "reference": str(self.guest_order.reference),
            "email": "wrong@example.com",
        }

        response = self.client.post(self.guest_lookup_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_guest_submits_incorrect_reference(self):
        data = {
            "reference": str(uuid.uuid4()),
            "email": "guest@example.com",
        }

        response = self.client.post(self.guest_lookup_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_guest_tries_to_look_up_an_account_order(self):
        data = {
            "reference": str(self.order1.reference),
            "email": self.customer.email,
        }

        response = self.client.post(self.guest_lookup_url, data)

        # The current endpoint permits lookup when both the
        # account order reference and email match.
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_guest_lookup_exceeds_throttle(self):
        data = {
            "reference": str(self.guest_order.reference),
            "email": "wrong@example.com",
        }

        # First five requests should be allowed.
        for _ in range(5):
            response = self.client.post(
                self.guest_lookup_url,
                data,
            )

            self.assertNotEqual(
                response.status_code,
                status.HTTP_429_TOO_MANY_REQUESTS,
            )

        # Sixth request should be throttled.
        response = self.client.post(
            self.guest_lookup_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )

    # ---------------------------------------------------------
    # ADMIN TRACKING TESTS
    # ---------------------------------------------------------

    def test_admin_updates_tracking_details(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "courier_name": "DHL",
            "tracking_number": "TRK12345",
            "tracking_url": "https://dhl.com/track/TRK12345",
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.order1.refresh_from_db()

        self.assertEqual(
            self.order1.courier_name,
            "DHL",
        )

        self.assertEqual(
            self.order1.tracking_number,
            "TRK12345",
        )

    def test_non_admin_updates_tracking(self):
        self.client.force_authenticate(user=self.customer)

        data = {
            "courier_name": "Hacker Express",
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_admin_ships_order_without_tracking_number(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "status": Order.Status.SHIPPED,
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertIn(
            "tracking number is required",
            str(response.data).lower(),
        )

    def test_admin_ships_an_unpaid_order(self):
        self.client.force_authenticate(user=self.admin)

        self.order1.payment_status = Order.PaymentStatus.PENDING
        self.order1.save()

        data = {
            "status": Order.Status.SHIPPED,
            "tracking_number": "TRK12345",
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertIn(
            "unpaid order",
            str(response.data).lower(),
        )

    def test_invalid_status_transition(self):
        self.client.force_authenticate(user=self.admin)

        self.order1.payment_status = Order.PaymentStatus.PENDING
        self.order1.status = Order.Status.PENDING_PAYMENT
        self.order1.save()

        data = {
            "status": Order.Status.DELIVERED,
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_valid_dispatch_transition(self):
        self.client.force_authenticate(user=self.admin)

        data = {
            "status": Order.Status.SHIPPED,
            "tracking_number": "TRK12345",
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        history = OrderStatusHistory.objects.filter(
            order=self.order1,
            new_status=Order.Status.SHIPPED,
        ).first()

        self.assertIsNotNone(history)

        self.assertEqual(
            history.previous_status,
            Order.Status.PROCESSING,
        )

        self.assertEqual(
            history.new_status,
            Order.Status.SHIPPED,
        )

    def test_valid_delivery_transition(self):
        self.client.force_authenticate(user=self.admin)

        self.order1.status = Order.Status.SHIPPED
        self.order1.save()

        data = {
            "status": Order.Status.DELIVERED,
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        history = OrderStatusHistory.objects.filter(
            order=self.order1,
            new_status=Order.Status.DELIVERED,
        ).first()

        self.assertIsNotNone(history)

        self.assertEqual(
            history.new_status,
            Order.Status.DELIVERED,
        )

    def test_duplicate_status_update(self):
        self.client.force_authenticate(user=self.admin)

        self.order1.status = Order.Status.SHIPPED
        self.order1.tracking_number = "TRK123"
        self.order1.save()

        history_count_before = OrderStatusHistory.objects.filter(
            order=self.order1,
        ).count()

        data = {
            "status": Order.Status.SHIPPED,
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        history_count_after = OrderStatusHistory.objects.filter(
            order=self.order1,
        ).count()

        self.assertEqual(
            history_count_before,
            history_count_after,
        )

    def test_customer_cannot_modify_history(self):
        self.client.force_authenticate(user=self.customer)

        data = {
            "status": Order.Status.DELIVERED,
        }

        response = self.client.patch(
            self.admin_tracking_url,
            data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
