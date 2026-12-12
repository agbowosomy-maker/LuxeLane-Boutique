import uuid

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

    # NEW FIELD: Tracks cumulative refunded amount in Naira
    refunded_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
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

    # A stable identifier supplied by the provider, where available.
    provider_event_id = models.CharField(
        max_length=255,
        blank=True,
        db_index=True,
    )

    payload_hash = models.CharField(max_length=64)

    # You likely want to track the status of processing this event
    status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.RECEIVED,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.event_type} ({self.event_id})"