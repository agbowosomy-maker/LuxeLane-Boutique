from django.contrib import admin
from django.db import transaction

from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.core.services.email_service import queue_email, send_queued_email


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

    def get_fieldsets(self, request, obj=None):
        """
        Dynamically adjust fieldsets based on permissions.
        Ordinary staff should not see payment records or customer data.
        """
        is_authorized = request.user.is_superuser or request.user.has_perm("orders.change_order")

        if not is_authorized:
            # Restricted view for ordinary staff
            return (
                ("Order Info", {
                    "fields": ("reference", "status", "customer_note")
                }),
                ("Delivery & Tracking", {
                    "fields": (
                        "delivery_method", "state", "city", "street_address", 
                        "landmark", "pickup_location", "delivery_instructions",
                        "courier_name", "tracking_number", "tracking_url", 
                        "estimated_delivery_date", "shipped_at", "delivered_at", "fulfilment_note",
                    )
                }),
            )

        # Full view for authorized administrators
        return (
            ("Order Info", {
                "fields": (
                    "reference", "user", "email", "first_name", "last_name", "phone",
                    "status", "payment_status", "customer_note",
                )
            }),
            ("Delivery & Tracking", {
                "fields": (
                    "delivery_method", "state", "city", "street_address", "landmark",
                    "pickup_location", "delivery_instructions",
                    "courier_name", "tracking_number", "tracking_url", 
                    "estimated_delivery_date", "shipped_at", "delivered_at", "fulfilment_note",
                )
            }),
            ("Financials", {
                "fields": (
                    "subtotal", "coupon_code", "coupon_discount", "points_redeemed",
                    "points_discount", "gift_wrap", "gift_message", "gift_wrap_fee",
                    "delivery_fee", "total",
                )
            }),
            ("Timestamps", {
                "fields": ("created_at", "updated_at")
            }),
        )

    def save_model(self, request, obj, form, change):
        """
        Trigger emails when status changes to SHIPPED or DELIVERED.
        """
        original_obj = Order.objects.get(pk=obj.pk) if change else None
        
        super().save_model(request, obj, form, change)

        if change and original_obj.status != obj.status:
            first_name = obj.user.first_name if obj.user and obj.user.first_name else "there"

            if obj.status == Order.Status.SHIPPED:
                transaction.on_commit(
                    lambda: send_queued_email(
                        queue_email(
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
                        ).pk
                    )
                )
                
            elif obj.status == Order.Status.DELIVERED:
                transaction.on_commit(
                    lambda: send_queued_email(
                        queue_email(
                            recipient=obj.email,
                            subject="Your LuxeLane order has been delivered",
                            template_name="order_delivered",
                            context={
                                "first_name": first_name,
                                "order_reference": str(obj.reference),
                            },
                            idempotency_key=f"delivery:{obj.reference}",
                        ).pk
                    )
                )


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "previous_status",
        "new_status",
        "changed_by",
        "created_at",
    )
    list_filter = (
        "new_status",
        "created_at",
    )
    search_fields = (
        "order__reference",
        "note",
    )
    readonly_fields = (
        "order",
        "previous_status",
        "new_status",
        "note",
        "changed_by",
        "created_at",
    )