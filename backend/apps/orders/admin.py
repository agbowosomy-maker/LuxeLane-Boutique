from django.contrib import admin
from django.db import transaction
from django.conf import settings

from apps.orders.models import Order, OrderItem
from apps.core.services.email_service import queue_email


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

    def save_model(self, request, obj, form, change):
        """
        Trigger emails when status changes to DISPATCHED or DELIVERED.
        """
        # Fetch the original order from the database to see if the status changed
        original_obj = Order.objects.get(pk=obj.pk) if change else None
        
        # Save the order first
        super().save_model(request, obj, form, change)

        if change and original_obj.status != obj.status:
            first_name = obj.user.first_name if obj.user and obj.user.first_name else "there"

            if obj.status == Order.Status.DISPATCHED:
                transaction.on_commit(
                    lambda: queue_email(
                        recipient=obj.email,
                        subject="Your LuxeLane order is on its way",
                        template_name="order_dispatched",
                        context={
                            "first_name": first_name,
                            "order_reference": str(obj.reference),
                            "tracking_number": getattr(obj, "tracking_number", ""),
                            "tracking_url": getattr(obj, "tracking_url", ""),
                        },
                        idempotency_key=f"dispatch:{obj.reference}",
                    )
                )
                
            elif obj.status == Order.Status.DELIVERED:
                transaction.on_commit(
                    lambda: queue_email(
                        recipient=obj.email,
                        subject="Your LuxeLane order has been delivered",
                        template_name="order_delivered",
                        context={
                            "first_name": first_name,
                            "order_reference": str(obj.reference),
                        },
                        idempotency_key=f"delivery:{obj.reference}",
                    )
                )