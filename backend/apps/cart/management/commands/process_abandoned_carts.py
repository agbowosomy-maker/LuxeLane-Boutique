from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.cart.models import AbandonedCartLog
from apps.cart.services.abandonment import (
    get_recovery_email,
    scan_abandoned_carts,
)
from apps.cart.services.recovery_emails import send_recovery_reminder


class Command(BaseCommand):

    help = "Detect abandoned carts and send eligible reminders."

    def handle(self, *args, **options):

        now = timezone.now()

        created = scan_abandoned_carts()

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created} abandoned cart log(s)."
            )
        )

        expired = AbandonedCartLog.objects.filter(
            status=AbandonedCartLog.Status.OPEN,
            expires_at__lte=now,
        ).update(
            status=AbandonedCartLog.Status.EXPIRED,
            updated_at=now,
        )

        self.stdout.write(
            f"Expired {expired} abandoned cart log(s)."
        )

        self.process_first_reminders(now)
        self.process_second_reminders(now)

    def process_first_reminders(self, now):

        first_reminder_hours = int(
            getattr(settings, "RECOVERY_FIRST_REMINDER_HOURS", 1)
        )

        eligible = AbandonedCartLog.objects.filter(
            status=AbandonedCartLog.Status.OPEN,
            first_reminder_at__isnull=True,
            abandoned_at__lte=now - timedelta(hours=first_reminder_hours),
            expires_at__gt=now,
        )

        for log in eligible.iterator():

            self.send_locked_reminder(log.pk, 1)

    def process_second_reminders(self, now):

        second_reminder_hours = int(
            getattr(settings, "RECOVERY_SECOND_REMINDER_HOURS", 24)
        )

        eligible = AbandonedCartLog.objects.filter(
            status=AbandonedCartLog.Status.OPEN,
            first_reminder_at__isnull=False,
            second_reminder_at__isnull=True,
            abandoned_at__lte=now - timedelta(hours=second_reminder_hours),
            expires_at__gt=now,
        )

        for log in eligible.iterator():

            self.send_locked_reminder(log.pk, 2)

    def send_locked_reminder(self, log_id, reminder_number):

        with transaction.atomic():

            log = (
                AbandonedCartLog.objects
                .select_for_update()
                .select_related("cart", "user")
                .get(pk=log_id)
            )

            current_time = timezone.now()

            if log.status != AbandonedCartLog.Status.OPEN:
                return

            if log.expires_at and log.expires_at <= current_time:
                log.status = AbandonedCartLog.Status.EXPIRED
                log.save(update_fields=["status", "updated_at"])
                return

            if reminder_number == 1 and log.first_reminder_at:
                return

            if reminder_number == 2:
                if not log.first_reminder_at:
                    return

                if log.second_reminder_at:
                    return

            # Recheck consent and resolved email (supports account email too).
            if not log.cart or not log.cart.recovery_email_consent:
                log.status = AbandonedCartLog.Status.EXPIRED
                log.save(update_fields=["status", "updated_at"])
                return

            if get_recovery_email(log.cart) != log.email:
                log.status = AbandonedCartLog.Status.EXPIRED
                log.save(update_fields=["status", "updated_at"])
                return

            send_recovery_reminder(log, reminder_number)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Reminder {reminder_number} processed for {log.email}"
                )
            )