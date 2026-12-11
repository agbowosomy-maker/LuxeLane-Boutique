
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import TransactionalEmail
from apps.core.services.email_service import send_queued_email


class Command(BaseCommand):

    help = "Retry failed transactional emails."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=50,
        )

        parser.add_argument(
            "--max-attempts",
            type=int,
            default=5,
        )

    def handle(self, *args, **options):
        limit = options["limit"]
        max_attempts = options["max_attempts"]

        if limit <= 0 or max_attempts <= 0:
            self.stderr.write(
                self.style.ERROR(
                    "Limit and max attempts must be positive."
                )
            )
            return

        records = list(
            TransactionalEmail.objects.filter(
                status=TransactionalEmail.Status.FAILED,
                attempts__lt=max_attempts,
            ).order_by("created_at")[:limit]
        )

        sent = 0
        failed = 0

        for record in records:
            if send_queued_email(record.pk):
                sent += 1
            else:
                failed += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Retry complete. Sent: {sent}, Failed: {failed}"
            )
        )
