from django.db import transaction
from django.core.exceptions import ValidationError

from apps.catalog.models import (
    ProductVariant,
    InventoryAdjustment,
)

from apps.returns.models import ReturnItemInspection


@transaction.atomic
def restock_returned_item(inspection_id, admin_user):
    inspection = (
        ReturnItemInspection.objects
        .select_for_update()
        .select_related("order_item")
        .get(pk=inspection_id)
    )

    if inspection.stock_restored:
        return inspection

    if inspection.condition != (
        ReturnItemInspection.Condition.RESTOCKABLE
    ):
        raise ValidationError(
            "Only items approved as restockable can be returned to stock."
        )

    if inspection.quantity_received <= 0:
        raise ValidationError(
            "Received quantity must be greater than zero."
        )

    order_item = inspection.order_item

    if inspection.quantity_received > order_item.quantity:
        raise ValidationError(
            "Received quantity cannot exceed the purchased quantity."
        )

    variant_id = order_item.variant_id

    if not variant_id:
        raise ValidationError(
            "This order item has no linked product variant. "
            "Manual inventory review is required."
        )

    variant = (
        ProductVariant.objects
        .select_for_update()
        .get(pk=variant_id)
    )

    previous_quantity = variant.stock_quantity

    variant.stock_quantity += inspection.quantity_received

    variant.save(
        update_fields=["stock_quantity"]
    )

    InventoryAdjustment.objects.create(
        variant=variant,
        changed_by=admin_user,
        previous_quantity=previous_quantity,
        new_quantity=variant.stock_quantity,
        reason=(
            f"Restocked from return request "
            f"{inspection.return_request_id}"
        ),
    )

    inspection.stock_restored = True

    inspection.save(
        update_fields=["stock_restored"]
    )

    return inspection