from django.conf import settings
from django.utils import timezone


def get_frontend_url():
    url = getattr(settings, "FRONTEND_URL", "http://localhost:5173")
    return str(url).rstrip("/")


def send_recovery_reminder(log, reminder_number):
    """Queue a cart recovery reminder email idempotently and record timestamp."""
    from apps.core.services.email_service import queue_email

    if reminder_number == 1 and log.first_reminder_at:
        return
    if reminder_number == 2 and log.second_reminder_at:
        return

    # send_queued_email prepends "emails/", so pass the base template name.
    template_name = (
        "cart_recovery_first"
        if reminder_number == 1
        else "cart_recovery_second"
    )

    idempotency_key = f"cart-recovery-{log.id}-reminder-{reminder_number}"

    queue_email(
        recipient=log.email,
        subject=(
            "Your LuxeLane bag is waiting"
            if reminder_number == 1
            else "A reminder about your LuxeLane bag"
        ),
        template_name=template_name,
        context={
            "recovery_url": f"{get_frontend_url()}/recover-cart/{log.recovery_token}",
            "cart_items": log.cart_snapshot,
            "subtotal": str(log.subtotal_snapshot),
            "expires_at": log.expires_at.isoformat() if log.expires_at else None,
        },
        idempotency_key=idempotency_key,
    )

    now = timezone.now()
    log.recovery_email_sent_at = now
    update_fields = ["recovery_email_sent_at", "updated_at"]

    if reminder_number == 1:
        log.first_reminder_at = now
        update_fields.append("first_reminder_at")
    elif reminder_number == 2:
        log.second_reminder_at = now
        update_fields.append("second_reminder_at")

    log.save(update_fields=update_fields)