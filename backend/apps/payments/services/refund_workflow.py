from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.payments.models import Payment, PaymentRefund
from apps.payments.services import paystack


@transaction.atomic
def reserve_refund(
    payment_id,
    amount,
    reason,
    admin_user,
):
    payment = (
        Payment.objects
        .select_for_update()
        .get(pk=payment_id)
    )

    amount = Decimal(str(amount))

    if not amount.is_finite() or amount <= 0:
        raise ValidationError(
            "Refund amount must be greater than zero."
        )

    if payment.status != Payment.Status.SUCCESS:
        raise ValidationError(
            "Only successfully paid transactions can be refunded."
        )

    if not reason or not reason.strip():
        raise ValidationError(
            "A refund reason is required."
        )

    pending_amount = sum(
        (
            refund.amount
            for refund in payment.refunds.filter(
                status__in=[
                    PaymentRefund.Status.PENDING,
                    PaymentRefund.Status.PROCESSING,
                ]
            )
        ),
        Decimal("0.00"),
    )

    remaining = (
        payment.amount
        - payment.refunded_amount
        - pending_amount
    )

    if amount > remaining:
        raise ValidationError(
            "Refund exceeds the remaining refundable balance."
        )

    return PaymentRefund.objects.create(
        payment=payment,
        order=payment.order,
        amount=amount,
        reason=reason.strip(),
        requested_by=admin_user,
        status=PaymentRefund.Status.PENDING,
    )


def submit_refund(refund_id):
    """
    Submit a reserved refund to Paystack.

    A refund remains PROCESSING until Paystack confirms
    that the refund has actually been processed.
    """

    refund = (
        PaymentRefund.objects
        .select_related("payment")
        .get(pk=refund_id)
    )

    if refund.status != PaymentRefund.Status.PENDING:
        raise ValidationError(
            "This refund is not awaiting submission."
        )

    transaction_reference = (
        refund.payment.provider_transaction_id
        or refund.payment.reference
    )

    response_data = paystack.refund_transaction(
        transaction_reference=transaction_reference,
        amount=refund.amount,
    )

    provider_reference = str(
        response_data.get("id", "")
    )

    provider_status = str(
        response_data.get("status", "")
    ).lower()

    PaymentRefund.objects.filter(
        pk=refund.pk,
        status=PaymentRefund.Status.PENDING,
    ).update(
        status=PaymentRefund.Status.PROCESSING,
        response_data=response_data,
        provider_reference=provider_reference,
    )

    refund.refresh_from_db()

    if provider_status in {"processed", "success", "successful"}:
        return complete_refund(
            refund.pk,
            provider_reference=provider_reference,
        )

    return refund


@transaction.atomic
def complete_refund(refund_id, provider_reference=""):
    refund = (
        PaymentRefund.objects
        .select_for_update()
        .select_related("payment", "order")
        .get(pk=refund_id)
    )

    payment = (
        Payment.objects
        .select_for_update()
        .get(pk=refund.payment_id)
    )

    if refund.status == PaymentRefund.Status.SUCCESS:
        return refund

    if refund.status != PaymentRefund.Status.PROCESSING:
        raise ValidationError(
            "Only processing refunds can be completed."
        )

    payment.refunded_amount += refund.amount
    payment.last_refunded_at = timezone.now()

    fully_refunded = (
        payment.refunded_amount >= payment.amount
    )

    if fully_refunded:
        payment.status = Payment.Status.REFUNDED

    payment.save(
        update_fields=[
            "refunded_amount",
            "last_refunded_at",
            "status",
            "updated_at",
        ]
    )

    refund.status = PaymentRefund.Status.SUCCESS
    refund.completed_at = timezone.now()

    if provider_reference:
        refund.provider_reference = provider_reference

    refund.save(
        update_fields=[
            "status",
            "completed_at",
            "provider_reference",
        ]
    )

    if fully_refunded:
        order = refund.order
        order.payment_status = "REFUNDED"
        order.status = "REFUNDED"

        order.save(
            update_fields=[
                "payment_status",
                "status",
                "updated_at",
            ]
        )

    return refund