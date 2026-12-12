import uuid

from django.db import transaction

from apps.cart.models import CartItem
from apps.cart.services import (
    add_item,
    get_or_create_guest_cart,
    get_or_create_user_cart,
    get_request_cart,
)
from apps.catalog.models import Product, ProductVariant


def _get_or_create_target_cart(request):
    cart = get_request_cart(request)
    if cart:
        return cart

    if request.user and request.user.is_authenticated:
        return get_or_create_user_cart(request.user)

    return get_or_create_guest_cart(uuid.uuid4())


@transaction.atomic
def restore_cart_snapshot(request, snapshot):
    """
    Restore a recovery snapshot into the customer's current cart
    using live catalog products, variants, stock, and current prices.
    """
    if not isinstance(snapshot, list) or not snapshot:
        return None

    cart = _get_or_create_target_cart(request)
    cart = type(cart).objects.select_for_update().get(pk=cart.pk)

    restored_any = False

    for saved_item in snapshot:
        if not isinstance(saved_item, dict):
            continue

        product = Product.objects.filter(
            id=saved_item.get("product_id"),
            is_active=True,
        ).first()

        if not product:
            continue

        variant = None
        variant_id = saved_item.get("variant_id")

        if variant_id:
            variant = ProductVariant.objects.filter(
                id=variant_id,
                product=product,
            ).first()

            if not variant:
                continue

        requested_qty = int(saved_item.get("quantity", 1) or 1)
        if requested_qty < 1:
            continue

        existing_item = CartItem.objects.filter(
            cart=cart,
            product=product,
            variant=variant,
            saved_for_later=False,
        ).first()
        existing_qty = existing_item.quantity if existing_item else 0

        if variant is not None:
            available_stock = max(0, int(variant.stock_quantity or 0))
        else:
            available_stock = max(
                0,
                int(getattr(product, "stock_quantity", 0) or 0),
            )

        qty_to_add = max(
            0,
            min(requested_qty, available_stock - existing_qty),
        )
        if qty_to_add < 1:
            continue

        try:
            add_item(
                cart=cart,
                product=product,
                variant=variant,
                quantity=qty_to_add,
            )
            restored_any = True
        except ValueError:
            continue

    return cart if restored_any else None