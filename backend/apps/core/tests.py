from django.test import TestCase

# Create your tests here.

from rest_framework.test import APITestCase
from django.urls import reverse


class CoreAPITests(APITestCase):

    def test_api_root_returns_success(self):
        response = self.client.get(reverse("api-root"))

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["name"],
            "LuxeLane Boutique API"
        )

        self.assertEqual(
            response.data["status"],
            "running"
        )

    def test_health_check_returns_success(self):
        response = self.client.get(reverse("health-check"))

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["status"],
            "ok"
        )

        self.assertEqual(
            response.data["service"],
            "LuxeLane Boutique API"
        )

    def test_health_check_is_public(self):
        response = self.client.get(reverse("health-check"))

        self.assertEqual(response.status_code, 200)
