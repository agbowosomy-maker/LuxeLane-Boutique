from datetime import timedelta

from django.db.models import Q
from django.utils import timezone

from apps.consultations.models import Consultation


ACTIVE_STATUSES = [
    Consultation.Status.PENDING,
    Consultation.Status.CONFIRMED,
]


def is_slot_available(start_time, duration_minutes=30):

    if timezone.is_naive(start_time):
        raise ValueError("Appointment time must be timezone-aware.")

    if start_time <= timezone.now():
        return False

    end_time = start_time + timedelta(
        minutes=duration_minutes
    )

    overlapping = Consultation.objects.filter(
        status__in=ACTIVE_STATUSES,
        appointment_start__lt=end_time,
    ).filter(
        appointment_start__gt=(
            start_time - timedelta(minutes=duration_minutes)
        )
    )

    return not overlapping.exists()