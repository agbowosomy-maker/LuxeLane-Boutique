
from django.contrib import admin

from apps.orders.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        "product_name",
        "brand_name",
        "sku",
        "variant_description",
        "unit_price_at_purchase",
        "quantity",
        "line_total",
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "email",
        "total",
        "delivery_method",
        "status",
        "payment_status",
        "created_at",
    )

    list_filter = (
        "status",
        "payment_status",
        "delivery_method",
        "created_at",
    )

    search_fields = (
        "reference",
        "email",
        "first_name",
        "last_name",
        "phone",
    )

    readonly_fields = (
        "reference",
        "subtotal",
        "coupon_code",
        "coupon_discount",
        "points_redeemed",
        "points_discount",
        "gift_wrap_fee",
        "delivery_fee",
        "total",
        "created_at",
        "updated_at",
    )

    inlines = [OrderItemInline]
