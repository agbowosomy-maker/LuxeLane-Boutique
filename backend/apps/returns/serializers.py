from rest_framework import serializers

from apps.orders.models import OrderItem
from apps.core.validators import validate_image_upload
from .models import (
    ReturnRequest,
    ReturnRequestItem,
    ReturnEvidence,
    ReturnStatusHistory,
)
from .services.eligibility import check_return_eligibility


class ReturnEvidenceSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(
        validators=[validate_image_upload]  # APPLIED VALIDATOR
    )

    class Meta:
        model = ReturnEvidence
        fields = ["id", "image", "caption", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at"]


class ReturnRequestItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="order_item.product_name",
        read_only=True,
    )
    unit_price = serializers.DecimalField(
        source="order_item.unit_price_at_purchase",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = ReturnRequestItem
        fields = [
            "id",
            "order_item",
            "product_name",
            "unit_price",
            "quantity",
            "item_reason",
        ]


class ReturnStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReturnStatusHistory
        fields = [
            "previous_status",
            "new_status",
            "note",
            "created_at",
        ]


class ReturnRequestSerializer(serializers.ModelSerializer):
    items = ReturnRequestItemSerializer(many=True)
    evidence = ReturnEvidenceSerializer(many=True, read_only=True)
    status_history = ReturnStatusHistorySerializer(many=True, read_only=True)

    class Meta:
        model = ReturnRequest
        fields = [
            "reference",
            "order",
            "request_type",
            "reason",
            "description",
            "customer_preference",
            "status",
            "items",
            "evidence",
            "status_history",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "reference",
            "status",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        order = attrs.get("order")

        if not order:
            raise serializers.ValidationError({
                "order": "An order is required."
            })

        request = self.context.get("request")
        user = request.user if request else None

        if user and user.is_authenticated:
            if order.user_id != user.id:
                raise serializers.ValidationError(
                    "You cannot request a return for another customer's order."
                )
        else:
            raise serializers.ValidationError(
                "Guest requests must be verified through the guest return endpoint."
            )

        eligible, message = check_return_eligibility(order)

        if not eligible:
            raise serializers.ValidationError(message)

        requested_items = attrs.get("items", [])

        if not requested_items:
            raise serializers.ValidationError({
                "items": "Select at least one order item."
            })

        seen_item_ids = set()

        for entry in requested_items:
            order_item = entry["order_item"]
            quantity = entry["quantity"]

            if order_item.order_id != order.id:
                raise serializers.ValidationError(
                    "One of the selected items does not belong to this order."
                )

            if order_item.id in seen_item_ids:
                raise serializers.ValidationError(
                    "An order item can only appear once in a request."
                )

            seen_item_ids.add(order_item.id)

            if quantity > order_item.quantity:
                raise serializers.ValidationError(
                    "Requested quantity exceeds the purchased quantity."
                )

            if quantity < 1:
                raise serializers.ValidationError(
                    "Quantity must be at least one."
                )

        return attrs