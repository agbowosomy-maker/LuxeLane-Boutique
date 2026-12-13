from decimal import Decimal

from rest_framework import serializers

from apps.payments.models import PaymentRefund


class PaymentInitialiseSerializer(serializers.Serializer):
    order_reference = serializers.UUIDField()

    # Required for guest checkout; optional for signed-in customers.
    email = serializers.EmailField(required=False)


class PaymentVerifySerializer(serializers.Serializer):
    reference = serializers.CharField(max_length=100)


class AdminRefundRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )

    reason = serializers.CharField(
        max_length=255,
        allow_blank=False,
        trim_whitespace=True,
    )


class AdminRefundSerializer(serializers.ModelSerializer):
    order_reference = serializers.CharField(
        source="order.reference",
        read_only=True,
    )

    class Meta:
        model = PaymentRefund
        fields = [
            "id",
            "reference",
            "order_reference",
            "amount",
            "reason",
            "status",
            "provider_reference",
            "created_at",
            "completed_at",
        ]
        read_only_fields = fields