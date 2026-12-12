from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.cart.models import AbandonedCartLog, Cart


def get_abandonment_minutes():
    return int(getattr(settings, "ABANDONMENT_MINUTES", 60))


def get_recovery_expiry_days():
    return int(getattr(settings, "RECOVERY_EXPIRY_DAYS", 7))


def build_cart_snapshot(cart):
    """Create a historical snapshot of active items in the cart."""
    snapshot = []
    subtotal = Decimal("0.00")

    active_items = (
        cart.items
        .filter(saved_for_later=False)
        .select_related("product", "product__brand", "variant")
    )

    for item in active_items:
        product = item.product

        unit_price = (
            item.variant.price_override
            if item.variant and item.variant.price_override is not None
            else product.price
        )
        unit_price = Decimal(str(unit_price))
        line_total = unit_price * item.quantity

        snapshot.append({
            "product_id": product.id,
            "product_name": product.name,
            "product_slug": product.slug,
            "brand_name": product.brand.name if product.brand else "",
            "variant_id": item.variant_id,
            "quantity": item.quantity,
            "unit_price": str(unit_price),
            "line_total": str(line_total),
        })

        subtotal += line_total

    return snapshot, subtotal


def get_recovery_email(cart):
    """Resolve the recipient only when recovery email consent is granted."""
    if not cart.recovery_email_consent:
        return ""

    if cart.recovery_email:
        return cart.recovery_email.strip().lower()

    if cart.user_id and cart.user.email:
        return cart.user.email.strip().lower()

    return ""


def create_abandoned_cart_log(cart):
    """Create one open recovery log for the current inactive cart cycle."""
    with transaction.atomic():
        locked_cart = (
            Cart.objects
            .select_for_update()
            .select_related("user")
            .get(pk=cart.pk)
        )

        email = get_recovery_email(locked_cart)
        if not email:
            return None

        snapshot, subtotal = build_cart_snapshot(locked_cart)
        if not snapshot:
            return None

        existing = AbandonedCartLog.objects.filter(
            cart=locked_cart,
            status=AbandonedCartLog.Status.OPEN,
        ).first()

        if existing:
            return existing

        now = timezone.now()
        expiry_days = get_recovery_expiry_days()

        return AbandonedCartLog.objects.create(
            cart=locked_cart,
            user=locked_cart.user,
            email=email,
            cart_snapshot=snapshot,
            subtotal_snapshot=subtotal,
            abandoned_at=now,
            expires_at=now + timedelta(days=expiry_days),
        )


def scan_abandoned_carts():
    """Find carts inactive for at least ABANDONMENT_MINUTES and log them."""
    abandonment_minutes = get_abandonment_minutes()
    cutoff = timezone.now() - timedelta(minutes=abandonment_minutes)

    carts = (
        Cart.objects
        .filter(
            updated_at__lte=cutoff,
            recovery_email_consent=True,
            items__saved_for_later=False,
        )
        .select_related("user")
        .distinct()
    )

    created = 0

    for cart in carts.iterator():
        log = create_abandoned_cart_log(cart)
        if log:
            created += 1

    return created


def invalidate_open_recovery_logs(cart):
    """Expire any open recovery logs when a cart is modified."""
    AbandonedCartLog.objects.filter(
        cart=cart,
        status=AbandonedCartLog.Status.OPEN,
    ).update(
        status=AbandonedCartLog.Status.EXPIRED,
        updated_at=timezone.now(),
    )


def mark_cart_recovered(cart, order=None):
    """Mark open abandoned cart logs for a cart as recovered."""
    if not cart:
        return 0

    now = timezone.now()
    return AbandonedCartLog.objects.filter(
        cart=cart,
        status=AbandonedCartLog.Status.OPEN,
    ).update(
        status=AbandonedCartLog.Status.RECOVERED,
        recovered_at=now,
        updated_at=now,
    )