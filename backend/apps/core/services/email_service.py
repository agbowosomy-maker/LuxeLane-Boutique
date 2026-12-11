
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone
from django.conf import settings

from apps.core.models import TransactionalEmail


def send_queued_email(email_id):
    """
    Render and send a queued email.

    Returns True when the email is successfully sent
    or has already been sent.

    Returns False when sending fails or the record
    does not exist.
    """

    try:
        email_record = TransactionalEmail.objects.get(
            pk=email_id
        )
    except TransactionalEmail.DoesNotExist:
        return False

    # Prevent duplicate emails.
    if email_record.status == TransactionalEmail.Status.SENT:
        return True

    html_template = (
        f"emails/{email_record.template_name}.html"
    )

    text_template = (
        f"emails/{email_record.template_name}.txt"
    )

    try:
        # Render HTML and plain-text email templates.
        html_message = render_to_string(
            html_template,
            email_record.context,
        )

        text_message = render_to_string(
            text_template,
            email_record.context,
        )

        # Prepare the email.
        message = EmailMultiAlternatives(
            subject=email_record.subject,
            body=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[email_record.recipient],
        )

        message.attach_alternative(
            html_message,
            "text/html",
        )

        # Send the email.
        sent_count = message.send(fail_silently=False)

        if sent_count < 1:
            raise RuntimeError("The email was not sent.")

        # Update the database record.
        email_record.status = TransactionalEmail.Status.SENT
        email_record.sent_at = timezone.now()
        email_record.attempts += 1
        email_record.last_error = ""

        email_record.save(update_fields=[
            "status",
            "sent_at",
            "attempts",
            "last_error",
        ])

        return True

    except Exception as exc:

        email_record.status = TransactionalEmail.Status.FAILED
        email_record.attempts += 1
        email_record.last_error = str(exc)

        email_record.save(update_fields=[
            "status",
            "attempts",
            "last_error",
        ])

        return False


def queue_email(
    recipient,
    subject,
    template_name,
    context,
    idempotency_key,
):
    """
    Create an email record and immediately attempt delivery.

    The idempotency key prevents duplicate email records
    and duplicate successful deliveries.
    """

    email_record, created = TransactionalEmail.objects.get_or_create(
        idempotency_key=idempotency_key,
        defaults={
            "recipient": recipient,
            "subject": subject,
            "template_name": template_name,
            "context": context,
            "status": TransactionalEmail.Status.PENDING,
        },
    )

    # Attempt delivery immediately.
    # Existing SENT records will not be sent again.
    send_queued_email(email_record.pk)

    email_record.refresh_from_db()

    return email_record
