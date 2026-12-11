from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Sum
from django.utils import timezone

from .models import Coupon, CouponRedemption


ZERO = Decimal("0.00")


def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def calculate_coupon_discount(coupon, subtotal):
    subtotal = money(subtotal)

    if coupon.discount_type == Coupon.DiscountType.PERCENTAGE:
        discount = subtotal * coupon.discount_value / Decimal("100")
    else:
        discount = coupon.discount_value

    if coupon.maximum_discount is not None:
        discount = min(discount, coupon.maximum_discount)

    return money(min(discount, subtotal))


def validate_coupon(coupon, subtotal, user=None):
    now = timezone.now()

    if not coupon.is_active:
        raise ValueError("This coupon is no longer active.")

    if coupon.starts_at > now:
        raise ValueError("This coupon is not available yet.")

    if coupon.expires_at and coupon.expires_at <= now:
        raise ValueError("This coupon has expired.")

    if coupon.max_uses is not None:
        if coupon.usage_count >= coupon.max_uses:
            raise ValueError("This coupon has reached its usage limit.")

    if money(subtotal) < coupon.minimum_order_amount:
        raise ValueError(
            f"Your order must be at least ₦{coupon.minimum_order_amount:,.2f}."
        )

    if user and user.is_authenticated:
        previous_uses = CouponRedemption.objects.filter(
            coupon=coupon,
            user=user,
        ).count()

        if previous_uses >= coupon.max_uses_per_customer:
            raise ValueError(
                "You have already used this coupon the maximum number of times."
            )

    return calculate_coupon_discount(coupon, subtotal)