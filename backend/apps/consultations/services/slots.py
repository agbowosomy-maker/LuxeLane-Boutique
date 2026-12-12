from datetime import datetime, time, timedelta

from django.utils import timezone

from apps.consultations.services.availability import (
    is_slot_available
)


OPENING_TIME = time(9, 0)
CLOSING_TIME = time(17, 0)

SLOT_DURATION = 30


def get_available_slots(selected_date):

    if selected_date < timezone.localdate():
        return []

    slots = []

    current = datetime.combine(
        selected_date,
        OPENING_TIME
    )

    end = datetime.combine(
        selected_date,
        CLOSING_TIME
    )

    while current + timedelta(
        minutes=SLOT_DURATION
    ) <= end:

        aware_start = timezone.make_aware(
            current,
            timezone.get_current_timezone()
        )

        if is_slot_available(
            aware_start,
            SLOT_DURATION
        ):
            slots.append(aware_start)

        current += timedelta(minutes=SLOT_DURATION)

    return slots