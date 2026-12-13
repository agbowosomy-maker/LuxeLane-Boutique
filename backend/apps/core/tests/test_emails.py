
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.core import mail

from apps.core.models import TransactionalEmail
from apps.core.services.email_service import (
    queue_email,
    send_queued_email,
)


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="LuxeLane <test@example.com>",
    SUPPORT_EMAIL="support@example.com",
)
class TransactionalEmailTests(TestCase):

    def test_email_is_queued(self):
        record = queue_email(
            recipient="customer@example.com",
            subject="Welcome",
            template_name="welcome",
            context={
                "first_name": "Customer",
                "shop_url": "http://localhost:5173/shop",
            },
            idempotency_key="welcome:test-user",
        )

        self.assertEqual(
            record.status,
            TransactionalEmail.Status.SENT,
        )

        self.assertEqual(len(mail.outbox), 1)

    def test_duplicate_email_is_not_sent_twice(self):
        kwargs = {
            "recipient": "customer@example.com",
            "subject": "Welcome",
            "template_name": "welcome",
            "context": {
                "first_name": "Customer",
                "shop_url": "http://localhost:5173/shop",
            },
            "idempotency_key": "welcome:duplicate-user",
        }

        queue_email(**kwargs)
        queue_email(**kwargs)

        self.assertEqual(len(mail.outbox), 1)

    def test_html_and_text_are_sent(self):
        queue_email(
            recipient="customer@example.com",
            subject="Welcome",
            template_name="welcome",
            context={
                "first_name": "Customer",
                "shop_url": "http://localhost:5173/shop",
            },
            idempotency_key="welcome:html-text",
        )

        self.assertEqual(len(mail.outbox), 1)
        self.assertTrue(
            mail.outbox[0].alternatives
        )

    def test_failed_email_can_be_retried(self):
        record = TransactionalEmail.objects.create(
            recipient="customer@example.com",
            subject="Welcome",
            template_name="welcome",
            context={
                "first_name": "Customer",
                "shop_url": "http://localhost:5173/shop",
            },
            idempotency_key="welcome:retry",
            status=TransactionalEmail.Status.FAILED,
            attempts=1,
        )

        result = send_queued_email(record.pk)

        record.refresh_from_db()

        self.assertTrue(result)
        self.assertEqual(
            record.status,
            TransactionalEmail.Status.SENT,
        )

        self.assertEqual(len(mail.outbox), 1)
