from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from rest_framework.test import APIClient

from apps.orders.models import Order
from apps.payments.models import Payment


class AdminAnalyticsPermissionTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Use your existing Phase 4 user manager and
        # Phase 21 administrator role implementation here.
        self.admin = self.create_admin_user()
        self.customer = self.create_customer_user()

    def create_admin_user(self):
        raise NotImplementedError(
            "Connect to your existing Phase 4 admin user setup."
        )

    def create_customer_user(self):
        raise NotImplementedError(
            "Connect to your existing Phase 4 customer user setup."
        )

    def test_anonymous_user_cannot_access_analytics(self):
        response = self.client.get(
            "/api/admin/analytics/overview/"
        )

        self.assertEqual(response.status_code, 401)

    def test_customer_cannot_access_analytics(self):
        self.client.force_authenticate(
            user=self.customer
        )

        response = self.client.get(
            "/api/admin/analytics/overview/"
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_analytics(self):
        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get(
            "/api/admin/analytics/overview/"
        )

        self.assertEqual(response.status_code, 200)


class AnalyticsDateFilterTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Replace with your actual admin fixture.
        self.admin = self.create_admin_user()
        self.client.force_authenticate(
            user=self.admin
        )

    def create_admin_user(self):
        raise NotImplementedError(
            "Connect to your existing Phase 4 admin user setup."
        )

    def test_invalid_start_date_is_rejected(self):
        response = self.client.get(
            "/api/admin/analytics/overview/",
            {
                "start_date": "not-a-date",
                "end_date": "2026-12-12",
            },
        )

        self.assertEqual(response.status_code, 400)

    def test_start_date_after_end_date_is_rejected(self):
        response = self.client.get(
            "/api/admin/analytics/overview/",
            {
                "start_date": "2026-12-12",
                "end_date": "2026-12-01",
            },
        )

        self.assertEqual(response.status_code, 400)

    def test_future_date_is_rejected(self):
        future = (
            timezone.localdate() + timedelta(days=5)
        )

        response = self.client.get(
            "/api/admin/analytics/overview/",
            {
                "start_date": future.isoformat(),
                "end_date": future.isoformat(),
            },
        )

        self.assertEqual(response.status_code, 400)

    def test_period_over_365_days_is_rejected(self):
        end = timezone.localdate()
        start = end - timedelta(days=365)

        response = self.client.get(
            "/api/admin/analytics/overview/",
            {
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
            },
        )

        self.assertEqual(response.status_code, 400)


class AnalyticsEndpointTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.admin = self.create_admin_user()

        self.client.force_authenticate(
            user=self.admin
        )

    def create_admin_user(self):
        raise NotImplementedError(
            "Connect to your existing Phase 4 admin user setup."
        )

    def test_sales_trend_accepts_daily_grouping(self):
        response = self.client.get(
            "/api/admin/analytics/sales-trend/",
            {"group_by": "day"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["group_by"], "day")

    def test_sales_trend_accepts_monthly_grouping(self):
        response = self.client.get(
            "/api/admin/analytics/sales-trend/",
            {"group_by": "month"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["group_by"], "month")

    def test_invalid_grouping_is_rejected(self):
        response = self.client.get(
            "/api/admin/analytics/sales-trend/",
            {"group_by": "year"},
        )

        self.assertEqual(response.status_code, 400)

    def test_product_breakdown_returns_expected_sections(self):
        response = self.client.get(
            "/api/admin/analytics/product-breakdown/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("categories", response.data)
        self.assertIn("brands", response.data)