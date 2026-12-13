
from django.db import transaction

from apps.orders.models import Order, OrderStatusHistory


# Allowed order fulfilment transitions.
#
# A paid order can be shipped directly from PROCESSING or moved
# through CONFIRMED first.
ALLOWED_ORDER_TRANSITIONS = {
    Order.Status.PENDING_PAYMENT: [],
    Order.Status.PROCESSING: [
        Order.Status.CONFIRMED,
        Order.Status.SHIPPED,
    ],
    Order.Status.CONFIRMED: [
        Order.Status.SHIPPED,
    ],
    Order.Status.SHIPPED: [
        Order.Status.DELIVERED,
    ],
    Order.Status.DELIVERED: [],
    Order.Status.CANCELLED: [],
    Order.Status.REFUNDED: [],
}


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

    # Repeating the current status must not create duplicate history.
    if previous_status == new_status:
        return locked_order, False

    allowed = ALLOWED_ORDER_TRANSITIONS.get(
        previous_status,
        [],
    )

    if new_status not in allowed:
        raise ValueError(
            f"Cannot change order status from "
            f"{previous_status} to {new_status}."
        )

    locked_order.status = new_status

    locked_order.save(
        update_fields=["status", "updated_at"]
    )

    OrderStatusHistory.objects.create(
        order=locked_order,
        previous_status=previous_status,
        new_status=new_status,
        note=note,
        changed_by=changed_by,
    )

    return locked_order, True
