from rest_framework import serializers

from apps.orders.delivery import (
    NIGERIAN_STATES,
    PICKUP_LOCATIONS,
    validate_delivery_address,
)
from apps.orders.models import Order, OrderItem, OrderStatusHistory


# ---------------------------------------------------------
# EXISTING CHECKOUT SERIALIZER
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# ORDER READ SERIALIZERS
# ---------------------------------------------------------

class OrderStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusHistory
        fields = [
            "previous_status",
            "new_status",
            "note",
            "changed_by",
            "created_at",
        ]
        read_only_fields = fields


class OrderItemReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_name",
            "brand_name",
            "sku",
            "variant_description",
            "unit_price_at_purchase",
            "quantity",
            "line_total",
        ]
        read_only_fields = fields


class OrderListSerializer(serializers.ModelSerializer):
    items = OrderItemReadSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "reference",
            "status",
            "payment_status",
            "delivery_method",
            "total",
            "item_count",
            "items",
            "created_at",
        ]
        read_only_fields = fields

    def get_item_count(self, obj):
        return sum(
            item.quantity for item in obj.items.all()
        )


class OrderDetailSerializer(serializers.ModelSerializer):
    items = OrderItemReadSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(
        many=True,
        read_only=True,
    )
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "reference",
            "first_name",
            "last_name",
            "email",
            "phone",
            "state",
            "city",
            "street_address",
            "landmark",
            "delivery_method",
            "pickup_location",
            "delivery_instructions",
            "subtotal",
            "coupon_code",
            "coupon_discount",
            "points_redeemed",
            "points_discount",
            "gift_wrap",
            "gift_message",
            "gift_wrap_fee",
            "delivery_fee",
            "total",
            "status",
            "payment_status",
            "courier_name",
            "tracking_number",
            "tracking_url",
            "estimated_delivery_date",
            "shipped_at",
            "delivered_at",
            "items",
            "status_history",
            "item_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_item_count(self, obj):
        return sum(
            item.quantity for item in obj.items.all()
        )


# ---------------------------------------------------------
# ORDER UPDATE SERIALIZERS
# ---------------------------------------------------------

class OrderTrackingUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=Order.Status.choices,
        required=False,
    )
    courier_name = serializers.CharField(
        max_length=120,
        required=False,
        allow_blank=True,
    )
    tracking_number = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
    )
    tracking_url = serializers.URLField(
        max_length=500,
        required=False,
        allow_blank=True,
    )
    estimated_delivery_date = serializers.DateField(
        required=False,
        allow_null=True,
    )
    fulfilment_note = serializers.CharField(
        required=False,
        allow_blank=True,
    )


# ---------------------------------------------------------
# ORDER RECEIPT SERIALIZERS (NEW)
# ---------------------------------------------------------

class ReceiptItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "product_name",
            "brand_name",
            "sku",
            "variant_description",
            "unit_price_at_purchase",
            "quantity",
            "line_total",
        ]
        read_only_fields = fields


class OrderReceiptSerializer(serializers.ModelSerializer):
    items = ReceiptItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "reference",
            "first_name",
            "last_name",
            "email",
            "phone",
            "street_address",
            "city",
            "state",
            "landmark",
            "delivery_method",
            "pickup_location",
            "subtotal",
            "coupon_code",
            "coupon_discount",
            "points_redeemed",
            "points_discount",
            "gift_wrap",
            "gift_message",
            "gift_wrap_fee",
            "delivery_fee",
            "total",
            "status",
            "payment_status",
            "items",
            "created_at",
        ]
        read_only_fields = fields