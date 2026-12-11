from rest_framework import serializers


class PaymentInitialiseSerializer(serializers.Serializer):
    order_reference = serializers.UUIDField()

    # Required for guest checkout; optional for signed-in customers.
    email = serializers.EmailField(required=False)


class PaymentVerifySerializer(serializers.Serializer):
    reference = serializers.CharField(max_length=100)