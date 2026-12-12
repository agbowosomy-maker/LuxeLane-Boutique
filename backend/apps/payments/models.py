import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models


class Payment(models.Model):

    class Status(models.TextChoices):
        INITIALISED = "INITIALISED", "Initialised"
        PENDING = "PENDING", "Pending"
        SUCCESS = "SUCCESS", "Successful"
        FAILED = "FAILED", "Failed"
        ABANDONED = "ABANDONED", "Abandoned"
        REFUNDED = "REFUNDED", "Refunded"

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="payments",
    )

    reference = models.CharField(
        max_length=100,
        unique=True,
        editable=False,
    )

    provider = models.CharField(
        max_length=30,
        default="PAYSTACK",
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    # Tracks cumulative refunded amount in Naira
    refunded_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    # Tracks the timestamp of the last refund
    last_refunded_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    currency = models.CharField(
        max_length=3,
        default="NGN",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.INITIALISED,
    )

    authorization_url = models.URLField(blank=True)
    access_code = models.CharField(max_length=150, blank=True)

    provider_transaction_id = models.CharField(
        max_length=100,
        blank=True,
    )

    channel = models.CharField(max_length=50, blank=True)
    gateway_response = models.CharField(max_length=255, blank=True)

    paid_at = models.DateTimeField(null=True, blank=True)

    raw_response = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["order", "status"]),
            models.Index(fields=["provider", "reference"]),
        ]

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"LL-{uuid.uuid4().hex.upper()}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference} - {self.status}"


class PaymentEvent(models.Model):
    class ProcessingStatus(models.TextChoices):
        RECEIVED = "RECEIVED", "Received"
        PROCESSED = "PROCESSED", "Processed"
        IGNORED = "IGNORED", "Ignored"
        FAILED = "FAILED", "Failed"

    event_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    payment = models.ForeignKey(
        "payments.Payment",
        on_delete=models.PROTECT,
        related_name="events",
    )

    event_type = models.CharField(max_length=100)

    provider_event_id = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
    )

    payload_hash = models.CharField(max_length=64)

    status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.RECEIVED,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.event_type} ({self.event_id})"


# ---------------------------------------------------------
# NEW MODEL: PAYMENT REFUND AUDIT TRAIL
# ---------------------------------------------------------

class PaymentRefund(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        SUCCESS = "SUCCESS", "Successful"
        FAILED = "FAILED", "Failed"

    payment = models.ForeignKey(
        "payments.Payment",
        on_delete=models.PROTECT,
        related_name="refunds",
    )

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="refunds",
    )

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    reason = models.CharField(
        max_length=255,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    provider_reference = models.CharField(
        max_length=150,
        blank=True,
    )

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="requested_payment_refunds",
    )

    response_data = models.JSONField(
        default=dict,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["payment", "status"]
            ),
            models.Index(
                fields=["order", "created_at"]
            ),
        ]

    def __str__(self):
        return (
            f"Refund {self.reference} - "
            f"{self.amount} NGN"
        )