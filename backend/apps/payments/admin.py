
from django.contrib import admin

from apps.payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "order",
        "amount",
        "currency",
        "provider",
        "status",
        "channel",
        "created_at",
    )

    list_filter = (
        "provider",
        "status",
        "currency",
        "created_at",
    )

    search_fields = (
        "reference",
        "order__email",
        "order__reference",
        "provider_transaction_id",
    )

    readonly_fields = (
        "reference",
        "provider",
        "amount",
        "currency",
        "authorization_url",
        "access_code",
        "provider_transaction_id",
        "channel",
        "gateway_response",
        "paid_at",
        "raw_response",
        "created_at",
        "updated_at",
    )
