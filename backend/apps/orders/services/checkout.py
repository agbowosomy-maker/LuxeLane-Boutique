
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.exceptions import ValidationError

from apps.cart.models import Cart
from apps.cart.promotion_services import (
    calculate_coupon_discount,
    validate_coupon,
)
from apps.loyalty.services import calculate_points_discount

from apps.orders.delivery import (
    PICKUP_LOCATIONS,
    get_delivery_fee,
    validate_delivery_address,
)


def calculate_checkout(cart, delivery_method):
    """
    Recalculate all checkout amounts using backend data.
    """

    from apps.cart.promotion_services import calculate_cart_subtotal

    subtotal = Decimal(str(calculate_cart_subtotal(cart)))

    if subtotal <= Decimal("0.00"):
        raise ValidationError("Your shopping bag is empty.")

    active_items = cart.items.filter(saved_for_later=False).select_related(
        "product", "variant", "product__brand"
    )

    if not active_items.exists():
        raise ValidationError("Your shopping bag is empty.")

    # Revalidate products and variants before order creation.
    for item in active_items:
        product = item.product

        if not product or not product.is_active:
            raise ValidationError(
                f"{item.product.name if item.product else 'A product'} is no longer available."
            )

        if item.quantity < 1:
            raise ValidationError("An item has an invalid quantity.")

        if item.variant:
            if item.variant.product_id != product.id:
                raise ValidationError("An item has an invalid product variant.")

            if item.variant.stock_quantity < item.quantity:
                raise ValidationError(
                    f"Insufficient stock for {product.name}."
                )
        elif product.stock_quantity < item.quantity:
            raise ValidationError(
                f"Insufficient stock for {product.name}."
            )

    coupon_discount = Decimal("0.00")
    coupon = cart.applied_coupon

    if coupon:
        validate_coupon(coupon, cart.user, subtotal)
        coupon_discount = Decimal(
            str(calculate_coupon_discount(coupon, subtotal))
        )

    points_discount = Decimal("0.00")
    points_requested = getattr(cart, "points_to_redeem", 0)

    if points_requested:
        if not cart.user or not cart.user.is_authenticated:
            raise ValidationError(
                "Sign in to redeem loyalty points."
            )

        points_discount = Decimal(
            str(calculate_points_discount(
                cart.user,
                points_requested,
                subtotal - coupon_discount,
            ))
        )

    gift_wrap_fee = (
        Decimal("2000.00")
        if getattr(cart, "gift_wrap", False)
        else Decimal("0.00")
    )

    delivery_fee = Decimal(
        str(get_delivery_fee(delivery_method, subtotal))
    )

    total = (
        subtotal
        - coupon_discount
        - points_discount
        + gift_wrap_fee
        + delivery_fee
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    if total < Decimal("0.00"):
        raise ValidationError("The checkout total is invalid.")

    return {
        "subtotal": subtotal,
        "coupon": coupon,
        "coupon_discount": coupon_discount,
        "points_redeemed": points_requested,
        "points_discount": points_discount,
        "gift_wrap": getattr(cart, "gift_wrap", False),
        "gift_message": getattr(cart, "gift_message", ""),
        "gift_wrap_fee": gift_wrap_fee,
        "delivery_fee": delivery_fee,
        "total": total,
        "items": list(active_items),
    }
