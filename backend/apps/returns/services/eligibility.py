
from datetime import timedelta

from django.conf import settings
from django.utils import timezone


RETURN_WINDOW_DAYS = getattr(
    settings,
    "RETURN_WINDOW_DAYS",
    14,
)


def check_return_eligibility(order):
    """
    Returns (is_eligible, message).

    Eligibility is checked against the delivery date,
    payment status and order status.
    """

    if order.payment_status != "PAID":
        return False, "Only paid orders can be returned."

    if order.status != "DELIVERED":
        return False, "The order must be delivered first."

    if not order.delivered_at:
        return False, "The delivery date is unavailable."

    deadline = order.delivered_at + timedelta(
        days=RETURN_WINDOW_DAYS
    )

    if timezone.now() > deadline:
        return False, "The return request window has expired."

    return True, "This order is eligible for a return request."
