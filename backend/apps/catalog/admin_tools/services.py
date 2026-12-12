from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import F

from apps.catalog.models import (
    InventoryAdjustment,
    Product,
    ProductVariant,
)


DEFAULT_LOW_STOCK_THRESHOLD = 5


def get_low_stock_threshold():
    return int(
        getattr(
            settings,
            "LOW_STOCK_THRESHOLD",
            DEFAULT_LOW_STOCK_THRESHOLD,
        )
    )


def get_inventory_summary():
    variants = ProductVariant.objects.select_related(
        "product"
    )

    total_variants = variants.count()

    out_of_stock = variants.filter(
        stock_quantity=0
    ).count()

    low_stock = variants.filter(
        stock_quantity__gt=0,
        stock_quantity__lte=get_low_stock_threshold(),
    ).count()

    available = variants.filter(
        stock_quantity__gt=get_low_stock_threshold()
    ).count()

    return {
        "total_variants": total_variants,
        "available_variants": available,
        "low_stock_variants": low_stock,
        "out_of_stock_variants": out_of_stock,
        "threshold": get_low_stock_threshold(),
    }


def get_low_stock_variants():
    return (
        ProductVariant.objects
        .select_related("product")
        .filter(
            stock_quantity__lte=get_low_stock_threshold()
        )
        .order_by("stock_quantity")
    )


@transaction.atomic
def update_variant_stock(variant_id, quantity, changed_by=None, reason=""):
    if quantity < 0:
        raise ValueError(
            "Stock quantity cannot be negative."
        )

    variant = (
        ProductVariant.objects
        .select_for_update()
        .get(pk=variant_id)
    )

    previous_quantity = variant.stock_quantity

    variant.stock_quantity = quantity

    variant.save(
        update_fields=["stock_quantity"]
    )

    if previous_quantity != quantity and changed_by is not None:
        InventoryAdjustment.objects.create(
            variant=variant,
            changed_by=changed_by,
            previous_quantity=previous_quantity,
            new_quantity=quantity,
            reason=reason,
        )

    return {
        "variant": variant,
        "previous_quantity": previous_quantity,
        "new_quantity": quantity,
    }