
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


class AdminDashboardPermissionTests(APITestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            email="customer@example.com",
            password="TestPassword123!"
        )

        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="TestPassword123!",
            is_staff=True
        )

    def test_anonymous_user_cannot_access_dashboard(self):
        response = self.client.get(
            "/api/admin/overview/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_customer_cannot_access_dashboard(self):
        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            "/api/admin/overview/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_access_dashboard(self):
        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get(
            "/api/admin/overview/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn(
            "total_customers",
            response.data
        )

        self.assertIn(
            "total_products",
            response.data
        )

        self.assertIn(
            "total_orders",
            response.data
        )

        self.assertIn(
            "total_revenue",
            response.data
        )

    def test_customer_cannot_access_recent_orders(self):
        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            "/api/admin/recent-orders/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_access_recent_orders(self):
        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get(
            "/api/admin/recent-orders/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn(
            "results",
            response.data
        )

    def test_customer_cannot_access_admin_health(self):
        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            "/api/admin/health/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
