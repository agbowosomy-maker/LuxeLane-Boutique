from django.contrib import admin

from apps.consultations.models import (
    ConsultationSlot,
    ConsultationBooking,
)


@admin.register(ConsultationSlot)
class ConsultationSlotAdmin(admin.ModelAdmin):

    list_display = [
        "consultation_type",
        "starts_at",
        "ends_at",
        "capacity",
        "is_active",
    ]

    list_filter = [
        "consultation_type",
        "is_active",
    ]

    ordering = ["starts_at"]


@admin.register(ConsultationBooking)
class ConsultationBookingAdmin(admin.ModelAdmin):

    list_display = [
        "reference",
        "full_name",
        "email",
        "slot",
        "status",
        "created_at",
    ]

    list_filter = [
        "status",
        "slot__consultation_type",
    ]

    search_fields = [
        "full_name",
        "email",
        "phone",
        "reference",
    ]

    readonly_fields = [
        "reference",
        "customer",
        "slot",
        "created_at",
        "updated_at",
        "cancelled_at",
    ]