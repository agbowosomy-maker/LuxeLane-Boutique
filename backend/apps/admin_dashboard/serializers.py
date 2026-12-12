
from rest_framework import serializers

from apps.orders.models import Order


class DashboardOverviewSerializer(serializers.Serializer):
    total_customers = serializers.IntegerField()
    total_products = serializers.IntegerField()
    total_orders = serializers.IntegerField()
    pending_orders = serializers.IntegerField()
    total_revenue = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )


class AdminRecentOrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "reference",
            "customer_name",
            "email",
            "status",
            "payment_status",
            "total",
            "item_count",
            "created_at",
        ]

    def get_customer_name(self, obj):
        if obj.user_id:
            name = obj.user.get_full_name().strip()

            if name:
                return name

        return f"{obj.first_name} {obj.last_name}".strip()

    def get_item_count(self, obj):
        return sum(item.quantity for item in obj.items.all())
