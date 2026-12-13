
from django.test import Client, SimpleTestCase


class CORSSecurityTests(SimpleTestCase):

    def setUp(self):
        self.client = Client()

    def test_invalid_origin_is_not_granted_cors_access(self):
        response = self.client.get(
            "/api/health/",
            HTTP_ORIGIN="https://untrusted-attacker.example",
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "Access-Control-Allow-Origin",
            response.headers,
        )

    def test_invalid_origin_preflight_does_not_receive_cors_permission(self):
        response = self.client.options(
            "/api/health/",
            HTTP_ORIGIN="https://untrusted-attacker.example",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
        )

        self.assertNotIn(
            "Access-Control-Allow-Origin",
            response.headers,
        )
