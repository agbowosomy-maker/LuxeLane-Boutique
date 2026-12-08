from django.test import TestCase
from django.urls import reverse


class CoreAPITests(TestCase):

    def test_api_root_returns_success(self):
        response = self.client.get(reverse("core-api-root"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["name"],
            "LuxeLane Boutique API"
        )
        self.assertEqual(
            response.json()["status"],
            "running"
        )

    def test_health_check_returns_success(self):
        response = self.client.get(reverse("health-check"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["status"],
            "ok"
        )
        self.assertEqual(
            response.json()["service"],
            "LuxeLane Boutique API"
        )

    def test_health_check_is_public(self):
        response = self.client.get(reverse("health-check"))

        self.assertEqual(response.status_code, 200)
