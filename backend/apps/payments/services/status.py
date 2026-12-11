
from django.db import transaction
from django.utils import timezone

from apps.payments.models import Payment


@transaction.atomic
def mark_payment_failed(payment_id, reason=""):
    payment = (
        Payment.objects
        .select_for_update()
        .get(pk=payment_id)
    )

    if payment.status == Payment.Status.SUCCESS:
        return payment

    if payment.status == Payment.Status.REFUNDED:
        return payment

    payment.status = Payment.Status.FAILED
    payment.gateway_response = reason[:500]
    payment.save(
        update_fields=["status", "gateway_response", "updated_at"]
    )

    return payment


@transaction.atomic
def mark_payment_abandoned(payment_id):
    payment = (
        Payment.objects
        .select_for_update()
        .get(pk=payment_id)
    )

    if payment.status in (
        Payment.Status.SUCCESS,
        Payment.Status.REFUNDED,
        Payment.Status.FAILED,
    ):
        return payment

    payment.status = Payment.Status.ABANDONED
    payment.save(update_fields=["status", "updated_at"])

    return payment
