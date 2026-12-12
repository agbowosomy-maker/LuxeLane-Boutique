
from django.db.models import Sum

from apps.returns.models import ReturnRequestItem


def validate_remaining_return_quantity(
    order_item,
    requested_quantity,
):
    already_requested = (
        ReturnRequestItem.objects
        .filter(
            order_item=order_item,
            return_request__status__in=[
                "SUBMITTED",
                "UNDER_REVIEW",
                "APPROVED",
                "ITEM_RECEIVED",
                "COMPLETED",
            ],
        )
        .aggregate(total=Sum("quantity"))["total"]
        or 0
    )

    remaining = order_item.quantity - already_requested

    if requested_quantity < 1 or requested_quantity > remaining:
        raise ValueError(
            f"Only {remaining} unit(s) are available for return."
        )
