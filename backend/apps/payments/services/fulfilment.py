from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.orders.models import Order
from apps.payments.models import Payment

from apps.payments.services.email_integration import (
    queue_payment_confirmation,
)

from apps.cart.services.abandonment import (
    mark_cart_recovered,
)

from apps.cart.models import Cart


class PaymentVerificationError(Exception):
    pass


def verify_payment_data(payment, data):
    """
    Validate Paystack's server-verified transaction data
    against the locally stored payment.
    """

    expected_amount = int(
        (
            payment.amount * Decimal("100")
        ).quantize(Decimal("1"))
    )

    if data.get("reference") != payment.reference:
        raise PaymentVerificationError(
            "Payment reference mismatch."
        )

    if data.get("status") != "success":
        raise PaymentVerificationError(
            "Payment was not successful."
        )

    if data.get("currency") != payment.currency:
        raise PaymentVerificationError(
            "Payment currency mismatch."
        )

    try:
        received_amount = int(
            data.get("amount", -1)
        )
    except (TypeError, ValueError):
        received_amount = -1

    if received_amount != expected_amount:
        raise PaymentVerificationError(
            "Payment amount mismatch."
        )

    if data.get("domain") not in ("test", "live"):
        raise PaymentVerificationError(
            "Invalid payment environment."
        )

    return True


def deduct_order_inventory(order):
    """
    Deduct stock under database row locks after
    successful payment verification.
    """

    from apps.catalog.models import (
        Product,
        ProductVariant,
    )

    for item in order.items.select_related(
        "product",
        "variant",
    ):

        if item.variant_id:
            variant = (
                ProductVariant.objects
                .select_for_update()
                .get(pk=item.variant_id)
            )

            if variant.stock_quantity < item.quantity:
                raise PaymentVerificationError(
                    f"Insufficient stock for {item.product_name}."
                )

            ProductVariant.objects.filter(
                pk=variant.pk
            ).update(
                stock_quantity=F("stock_quantity") - item.quantity
            )

        elif item.product_id:
            product = (
                Product.objects
                .select_for_update()
                .get(pk=item.product_id)
            )

            if not hasattr(product, "stock_quantity"):
                raise PaymentVerificationError(
                    f"Stock tracking is not configured for {item.product_name}."
                )

            if product.stock_quantity < item.quantity:
                raise PaymentVerificationError(
                    f"Insufficient stock for {item.product_name}."
                )

            Product.objects.filter(
                pk=product.pk
            ).update(
                stock_quantity=F("stock_quantity") - item.quantity
            )


def record_coupon_redemption(order):
    """
    Record coupon usage once for a successfully paid order.
    """

    if not order.coupon_code:
        return

    from apps.cart.models import (
        Coupon,
        CouponRedemption,
    )

    coupon = (
        Coupon.objects
        .select_for_update()
        .get(code=order.coupon_code)
    )

    if (
        coupon.max_uses
        and coupon.usage_count >= coupon.max_uses
    ):
        raise PaymentVerificationError(
            "The coupon usage limit has been reached."
        )

    redemption, created = CouponRedemption.objects.get_or_create(
        coupon=coupon,
        order_reference=str(order.reference),
        defaults={
            "user": order.user,
            "email": order.email,
        },
    )

    if created:
        coupon.usage_count = F("usage_count") + 1
        coupon.save(update_fields=["usage_count"])


def process_loyalty_for_paid_order(order):
    """
    Process loyalty points only for successfully paid orders.
    """

    if not order.user_id:
        return

    from apps.loyalty.services import (
        redeem_points,
        award_points,
    )

    if order.points_redeemed:
        redeem_points(
            user=order.user,
            points=order.points_redeemed,
            order_reference=str(order.reference),
        )

    eligible_spend = max(
        Decimal("0.00"),
        order.subtotal
        - order.coupon_discount
        - order.points_discount,
    )

    if eligible_spend > 0:
        award_points(
            user=order.user,
            amount=eligible_spend,
            order_reference=str(order.reference),
        )


@transaction.atomic
def fulfil_successful_payment(payment_id, data):
    """
    Atomically mark a verified payment and its order as paid.

    Repeated verification of the same successful payment
    does not repeat inventory or loyalty processing.
    """

    payment = (
        Payment.objects
        .select_for_update()
        .select_related("order", "order__user")
        .get(pk=payment_id)
    )

    order = (
        Order.objects
        .select_for_update()
        .get(pk=payment.order_id)
    )

    verify_payment_data(payment, data)

    if payment.status == Payment.Status.SUCCESS:
        return order

    if order.payment_status == Order.PaymentStatus.PAID:
        raise PaymentVerificationError(
            "This order has already been paid using another payment attempt."
        )

    if order.payment_status != Order.PaymentStatus.PENDING:
        raise PaymentVerificationError(
            "This order is not awaiting payment."
        )

    # All fulfilment actions happen within this transaction.
    deduct_order_inventory(order)

    record_coupon_redemption(order)

    process_loyalty_for_paid_order(order)

    payment.status = Payment.Status.SUCCESS

    payment.provider_transaction_id = str(
        data.get("id", "")
    )

    payment.channel = data.get("channel", "")

    payment.gateway_response = data.get(
        "gateway_response",
        "",
    )

    payment.paid_at = timezone.now()

    payment.raw_response = data

    payment.save()

    order.payment_status = Order.PaymentStatus.PAID

    order.status = Order.Status.PROCESSING

    order.save(
        update_fields=[
            "payment_status",
            "status",
            "updated_at",
        ]
    )

    transaction.on_commit(
        lambda: queue_payment_confirmation(payment.pk)
    )

    def recover_abandoned_cart():
        cart = None

        if getattr(order, "source_cart_id", None):
            cart = Cart.objects.filter(
                pk=order.source_cart_id
            ).first()

        if not cart and order.user_id:
            cart = Cart.objects.filter(
                user_id=order.user_id
            ).first()

        if cart:
            mark_cart_recovered(
                cart,
                order=order,
            )

    transaction.on_commit(recover_abandoned_cart)

    return order