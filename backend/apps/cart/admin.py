from django.contrib import admin

from .models import Coupon, CouponRedemption


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "discount_type",
        "discount_value",
        "usage_count",
        "max_uses",
        "is_active",
        "expires_at",
    )

    list_filter = (
        "discount_type",
        "is_active",
        "starts_at",
        "expires_at",
    )

    search_fields = ("code", "description")

    readonly_fields = ("usage_count", "created_at")

    ordering = ("-created_at",)


@admin.register(CouponRedemption)
class CouponRedemptionAdmin(admin.ModelAdmin):
    list_display = (
        "coupon",
        "user",
        "order_reference",
        "redeemed_at",
    )

    list_filter = ("coupon", "redeemed_at")
    search_fields = (
        "coupon__code",
        "user__email",
        "order_reference",
    )

    readonly_fields = (
        "coupon",
        "user",
        "order_reference",
        "redeemed_at",
    ) 