
from django.db import transaction

from apps.orders.models import Order, OrderStatusHistory


@transaction.atomic
def record_order_status(
    *,
    order,
    new_status,
    changed_by=None,
    note="",
):
    locked_order = (
        Order.objects
        .select_for_update()
        .get(pk=order.pk)
    )

    previous_status = locked_order.status

    if previous_status == new_status:
        return locked_order, False

    allowed_transitions = {
        "PENDING_PAYMENT": [],
        "PROCESSING": ["CONFIRMED"],
        "CONFIRMED": ["SHIPPED"],
        "SHIPPED": ["DELIVERED"],
        "DELIVERED": [],
        "CANCELLED": [],
        "REFUNDED": [],
    }

    allowed = allowed_transitions.get(
        previous_status,
        [],
    )

    if new_status not in allowed:
        raise ValueError(
            f"Cannot change order status from "
            f"{previous_status} to {new_status}."
        )

    locked_order.status = new_status

    OrderStatusHistory.objects.create(
        order=locked_order,
        previous_status=previous_status,
        new_status=new_status,
        note=note,
        changed_by=changed_by,
    )

    locked_order.save(
        update_fields=["status", "updated_at"]
    )

    return locked_order, True
