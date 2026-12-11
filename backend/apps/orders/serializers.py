
from rest_framework import serializers

from apps.orders.delivery import (
    NIGERIAN_STATES,
    PICKUP_LOCATIONS,
    validate_delivery_address,
)
from apps.orders.models import Order


class CheckoutSerializer(serializers.Serializer):
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=30)

    delivery_method = serializers.ChoiceField(
        choices=Order.DeliveryMethod.choices
    )

    state = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    city = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    street_address = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )
    landmark = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )
    pickup_location = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
    )
    delivery_instructions = serializers.CharField(
        required=False,
        allow_blank=True,
    )
    customer_note = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    def validate(self, attrs):
        method = attrs["delivery_method"]

        if method == Order.DeliveryMethod.PICKUP:
            location = attrs.get("pickup_location", "")

            if location not in PICKUP_LOCATIONS:
                raise serializers.ValidationError({
                    "pickup_location": "Please select a valid pickup location."
                })

        else:
            state = attrs.get("state", "")
            city = attrs.get("city", "")
            street = attrs.get("street_address", "")

            try:
                validate_delivery_address(state, city, street)
            except ValueError as exc:
                raise serializers.ValidationError({
                    "delivery_address": str(exc)
                })

        return attrs
