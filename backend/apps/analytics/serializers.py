from rest_framework import serializers


class RevenueSummarySerializer(serializers.Serializer):
    gross_revenue = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    refund_total = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    net_revenue = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    paid_orders = serializers.IntegerField()
    average_order_value = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )


class OrderSummarySerializer(serializers.Serializer):
    total_orders = serializers.IntegerField()
    paid_orders = serializers.IntegerField()
    pending_payment = serializers.IntegerField()
    failed_payments = serializers.IntegerField()


class SalesTrendSerializer(serializers.Serializer):
    date = serializers.CharField()
    revenue = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    orders = serializers.IntegerField()