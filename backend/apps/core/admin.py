
from django.contrib import admin

from .models import TransactionalEmail


@admin.register(TransactionalEmail)
class TransactionalEmailAdmin(admin.ModelAdmin):

    list_display = (
        "recipient",
        "subject",
        "status",
        "attempts",
        "created_at",
        "sent_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "recipient",
        "subject",
        "idempotency_key",
    )

    readonly_fields = (
        "recipient",
        "subject",
        "template_name",
        "context",
        "idempotency_key",
        "status",
        "attempts",
        "last_error",
        "sent_at",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
