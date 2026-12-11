from django.contrib import admin

from .models import LoyaltyAccount, LoyaltyTransaction


@admin.register(LoyaltyAccount)
class LoyaltyAccountAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "points_balance",
        "lifetime_points_earned",
        "updated_at",
    )

    search_fields = ("user__email",)
    readonly_fields = (
        "points_balance",
        "lifetime_points_earned",
    )


@admin.register(LoyaltyTransaction)
class LoyaltyTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "account",
        "transaction_type",
        "points",
        "order_reference",
        "created_at",
    )

    list_filter = ("transaction_type", "created_at")
    search_fields = (
        "account__user__email",
        "order_reference",
    )

    readonly_fields = (
        "account",
        "transaction_type",
        "points",
        "description",
        "order_reference",
        "idempotency_key",
        "created_at",
    )