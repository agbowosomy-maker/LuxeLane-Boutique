from django.conf import settings
from apps.core.services.email_service import queue_email, send_queued_email
from apps.payments.models import Payment


def queue_payment_confirmation(payment_id):
    try:
        payment = Payment.objects.select_related(
            "order",
            "order__user",
        ).get(pk=payment_id)
    except Payment.DoesNotExist:
        return

    order = payment.order

    if payment.status != Payment.Status.SUCCESS:
        return

    user = order.user
    first_name = (
        user.first_name
        if user and user.first_name
        else "there"
    )

    email_record = queue_email(
        recipient=order.email,
        subject=f"Payment confirmed - {order.reference}",
        template_name="payment_confirmation",
        context={
            "first_name": first_name,
            "order_reference": str(order.reference),
            "payment_reference": payment.reference,
            "amount_paid": f"₦{payment.amount:,.2f}",
            "order_url": f"{settings.FRONTEND_URL}/order/{order.reference}",
        },
        idempotency_key=f"payment-confirmation:{order.reference}",
    )

    # Trigger the actual send
    send_queued_email(email_record.pk)