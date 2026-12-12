from django.db import transaction
from django.core.exceptions import ValidationError

from apps.payments.models import PaymentRefund
from apps.payments.services.refund_workflow import (
    complete_refund,
)


@transaction.atomic
def process_refund_success(
    refund_id,
    provider_reference="",
):
    refund = (
        PaymentRefund.objects
        .select_for_update()
        .get(pk=refund_id)
    )

    if refund.status == PaymentRefund.Status.SUCCESS:
        return refund

    return complete_refund(
        refund_id=refund.id,
        provider_reference=provider_reference,
    )


@transaction.atomic
def process_refund_failure(refund_id, provider_data=None):
    refund = (
        PaymentRefund.objects
        .select_for_update()
        .get(pk=refund_id)
    )

    if refund.status == PaymentRefund.Status.SUCCESS:
        raise ValidationError(
            "A completed refund cannot be marked as failed."
        )

    if refund.status == PaymentRefund.Status.FAILED:
        return refund

    refund.status = PaymentRefund.Status.FAILED
    refund.response_data = provider_data or {}

    refund.save(
        update_fields=[
            "status",
            "response_data",
        ]
    )

    return refund