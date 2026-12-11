from decimal import Decimal

from django.test import SimpleTestCase, TestCase
from django.core.exceptions import ValidationError

from apps.orders.delivery import (
    get_delivery_fee,
    validate_delivery_address,
)
from apps.orders.models import Order
from apps.orders.serializers import CheckoutSerializer


class DeliveryValidationTests(SimpleTestCase):

    def test_valid_delivery_address(self):
        self.assertTrue(
            validate_delivery_address(
                "Rivers",
                "Port Harcourt",
                "12 Example Street",
            )
        )

    def test_invalid_state_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_delivery_address(
                "Invalid State",
                "Port Harcourt",
                "12 Example Street",
            )

    def test_missing_city_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_delivery_address(
                "Rivers",
                "",
                "12 Example Street",
            )

    def test_missing_street_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_delivery_address(
                "Rivers",
                "Port Harcourt",
                "",
            )


class DeliveryFeeTests(SimpleTestCase):

    def test_standard_delivery_fee(self):
        fee = get_delivery_fee("STANDARD", Decimal("50000"))
        self.assertEqual(fee, Decimal("2500.00"))

    def test_free_standard_delivery_threshold(self):
        fee = get_delivery_fee("STANDARD", Decimal("100000"))
        self.assertEqual(fee, Decimal("0.00"))

    def test_express_delivery_fee(self):
        fee = get_delivery_fee("EXPRESS", Decimal("50000"))
        self.assertEqual(fee, Decimal("5000.00"))

    def test_pickup_is_free(self):
        fee = get_delivery_fee("PICKUP", Decimal("50000"))
        self.assertEqual(fee, Decimal("0.00"))

    def test_invalid_delivery_method(self):
        with self.assertRaises(ValueError):
            get_delivery_fee("INVALID", Decimal("50000"))


class CheckoutSerializerTests(SimpleTestCase):

    def valid_data(self):
        return {
            "email": "customer@example.com",
            "first_name": "Ada",
            "last_name": "Okafor",
            "phone": "08012345678",
            "delivery_method": "STANDARD",
            "state": "Rivers",
            "city": "Port Harcourt",
            "street_address": "12 Example Street",
        }

    def test_valid_delivery_checkout(self):
        serializer = CheckoutSerializer(data=self.valid_data())
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_guest_email_is_required(self):
        data = self.valid_data()
        data.pop("email")

        serializer = CheckoutSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_pickup_requires_valid_location(self):
        data = self.valid_data()
        data["delivery_method"] = "PICKUP"
        data["pickup_location"] = "Unknown location"

        serializer = CheckoutSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_pickup_does_not_require_delivery_address(self):
        data = self.valid_data()
        data["delivery_method"] = "PICKUP"
        data["pickup_location"] = (
            "LuxeLane Pickup Point - Port Harcourt"
        )
        data.pop("state")
        data.pop("city")
        data.pop("street_address")

        serializer = CheckoutSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)