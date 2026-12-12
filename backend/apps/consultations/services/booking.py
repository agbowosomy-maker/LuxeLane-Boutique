from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.consultations.models import (
    ConsultationSlot,
    ConsultationBooking,
)


@transaction.atomic
def create_booking(
    *,
    customer,
    slot_id,
    full_name,
    email,
    phone,
    notes="",
):
    slot = (
        ConsultationSlot.objects
        .select_for_update()
        .filter(
            id=slot_id,
            is_active=True,
        )
        .first()
    )

    if not slot:
        raise ValidationError(
            "This appointment is no longer available."
        )

    if slot.starts_at <= timezone.now():
        raise ValidationError(
            "You cannot book an appointment in the past."
        )

    if slot.ends_at <= slot.starts_at:
        raise ValidationError(
            "This appointment has an invalid time range."
        )

    if slot.remaining_capacity <= 0:
        raise ValidationError(
            "This appointment is fully booked."
        )

    existing_booking = ConsultationBooking.objects.filter(
        customer=customer,
        slot=slot,
        status__in=[
            ConsultationBooking.Status.PENDING,
            ConsultationBooking.Status.CONFIRMED,
        ],
    ).exists()

    if existing_booking:
        raise ValidationError(
            "You already have a booking for this appointment."
        )

    return ConsultationBooking.objects.create(
        customer=customer,
        slot=slot,
        full_name=full_name,
        email=email,
        phone=phone,
        notes=notes,
    )


@transaction.atomic
def cancel_booking(*, booking_id, customer, reason=""):
    booking = (
        ConsultationBooking.objects
        .select_for_update()
        .select_related("slot")
        .filter(
            id=booking_id,
            customer=customer,
        )
        .first()
    )

    if not booking:
        raise ValidationError("Booking not found.")

    if booking.status not in [
        ConsultationBooking.Status.PENDING,
        ConsultationBooking.Status.CONFIRMED,
    ]:
        raise ValidationError(
            "This booking cannot be cancelled."
        )

    if booking.slot.starts_at <= timezone.now():
        raise ValidationError(
            "This appointment can no longer be cancelled."
        )

    # Point A: Configurable Cancellation Deadline (e.g., 24 hours before start)
    # You can change this to pull from a settings variable or a model field.
    cancellation_deadline = booking.slot.starts_at - timezone.timedelta(hours=24)
    if timezone.now() > cancellation_deadline:
        raise ValidationError(
            "Cancellations must be made at least 24 hours before the appointment."
        )

    booking.status = ConsultationBooking.Status.CANCELLED
    booking.cancellation_reason = reason
    booking.cancelled_at = timezone.now()

    booking.save(
        update_fields=[
            "status",
            "cancellation_reason",
            "cancelled_at",
            "updated_at",
        ]
    )

    return booking