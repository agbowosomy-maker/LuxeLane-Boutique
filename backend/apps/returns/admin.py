
from django.contrib import admin

from .models import (
    ReturnRequest,
    ReturnRequestItem,
    ReturnEvidence,
    ReturnStatusHistory,
)


class ReturnRequestItemInline(admin.TabularInline):
    model = ReturnRequestItem
    extra = 0
    readonly_fields = [
        "order_item",
        "quantity",
        "item_reason",
    ]


class ReturnEvidenceInline(admin.TabularInline):
    model = ReturnEvidence
    extra = 0
    readonly_fields = [
        "image",
        "caption",
        "uploaded_at",
    ]


class ReturnStatusHistoryInline(admin.TabularInline):
    model = ReturnStatusHistory
    extra = 0
    readonly_fields = [
        "previous_status",
        "new_status",
        "note",
        "changed_by",
        "created_at",
    ]
    can_delete = False


@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):

    list_display = [
        "reference",
        "order",
        "request_type",
        "status",
        "customer_email",
        "created_at",
    ]

    list_filter = [
        "status",
        "request_type",
        "created_at",
    ]

    search_fields = [
        "reference",
        "customer_email",
        "order__reference",
    ]

    readonly_fields = [
        "reference",
        "created_at",
        "updated_at",
        "reviewed_at",
        "completed_at",
    ]

    inlines = [
        ReturnRequestItemInline,
        ReturnEvidenceInline,
        ReturnStatusHistoryInline,
    ]


admin.site.register(ReturnRequestItem)
admin.site.register(ReturnEvidence)
admin.site.register(ReturnStatusHistory)
