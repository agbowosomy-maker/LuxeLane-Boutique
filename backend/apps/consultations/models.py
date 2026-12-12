import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError


class ConsultationSlot(models.Model):

    class ConsultationType(models.TextChoices):
        STYLING = "STYLING", "Personal Styling"
        SHADE_MATCH = "SHADE_MATCH", "Beauty Shade Match"

    consultation_type = models.CharField(
        max_length=20,
        choices=ConsultationType.choices,
    )

    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()

    capacity = models.PositiveIntegerField(default=1)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]
        indexes = [
            models.Index(fields=["consultation_type", "starts_at"]),
            models.Index(fields=["is_active", "starts_at"]),
        ]

    def clean(self):
        if self.ends_at and self.starts_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "End time must be after start time."})
        
        if self.capacity < 1:
            raise ValidationError({"capacity": "Capacity must be at least 1."})

        # Prevent reducing capacity below active bookings
        if self.pk:
            active_bookings = self.bookings.filter(
                status__in=[
                    ConsultationBooking.Status.PENDING,
                    ConsultationBooking.Status.CONFIRMED,
                ]
            ).count()
            if self.capacity < active_bookings:
                raise ValidationError(
                    {"capacity": f"Cannot reduce capacity below {active_bookings} active bookings."}
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.get_consultation_type_display()} "
            f"- {self.starts_at:%d %b %Y, %H:%M}"
        )

    @property
    def remaining_capacity(self):
        booked = self.bookings.filter(
            status__in=[
                ConsultationBooking.Status.PENDING,
                ConsultationBooking.Status.CONFIRMED,
            ]
        ).count()
        return max(0, self.capacity - booked)


class ConsultationBooking(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="consultation_bookings",
    )

    slot = models.ForeignKey(
        ConsultationSlot,
        on_delete=models.PROTECT,
        related_name="bookings",
    )

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)

    notes = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    cancellation_reason = models.CharField(max_length=250, blank=True)
    
    # Track who cancelled
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cancelled_consultations",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["customer", "status"]),
            models.Index(fields=["slot", "status"]),
        ]

    def __str__(self):
        return f"{self.full_name} - {self.reference}"