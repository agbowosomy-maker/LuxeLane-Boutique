import uuid

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.core.exceptions import ValidationError


class ReturnRequest(models.Model):

    class RequestType(models.TextChoices):
        RETURN = "RETURN", "Return"
        EXCHANGE = "EXCHANGE", "Exchange"

    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        IN_TRANSIT = "IN_TRANSIT", "In Transit"
        ITEM_RECEIVED = "ITEM_RECEIVED", "Item received"
        INSPECTED = "INSPECTED", "Inspected"
        REFUND_PENDING = "REFUND_PENDING", "Refund Pending"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="return_requests",
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="return_requests",
        null=True,
        blank=True,
    )

    customer_email = models.EmailField()

    request_type = models.CharField(
        max_length=10,
        choices=RequestType.choices,
    )

    reason = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED,
    )

    customer_preference = models.CharField(
        max_length=20,
        choices=[
            ("REFUND", "Refund"),
            ("EXCHANGE", "Exchange"),
        ],
        default="REFUND",
    )

    admin_note = models.TextField(blank=True)

    # NEW: Warehouse inspection fields
    inspection_note = models.TextField(
        blank=True,
        help_text="Notes from the warehouse inspection team."
    )
    
    is_restockable = models.BooleanField(
        default=False,
        help_text="Whether the received item is suitable to be added back to inventory."
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_return_requests",
    )

    reviewed_at = models.DateTimeField(null=True, blank=True)

    completed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["order", "status"]),
            models.Index(fields=["customer_email", "created_at"]),
        ]

    def __str__(self):
        return f"Return {self.reference} - {self.order.reference}"


class ReturnRequestItem(models.Model):

    return_request = models.ForeignKey(
        ReturnRequest,
        on_delete=models.CASCADE,
        related_name="items",
    )

    order_item = models.ForeignKey(
        "orders.OrderItem",
        on_delete=models.PROTECT,
        related_name="return_request_items",
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    item_reason = models.CharField(max_length=100, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["return_request", "order_item"],
                name="unique_return_request_order_item",
            )
        ]

    def clean(self):
        from django.db.models import Sum
        
        if not self.pk or 'quantity' in getattr(self, '_changed_fields', {}):
            # Include all active statuses to prevent over-requesting
            active_statuses = [
                ReturnRequest.Status.SUBMITTED,
                ReturnRequest.Status.UNDER_REVIEW,
                ReturnRequest.Status.APPROVED,
                ReturnRequest.Status.IN_TRANSIT,
                ReturnRequest.Status.ITEM_RECEIVED,
                ReturnRequest.Status.INSPECTED,
                ReturnRequest.Status.REFUND_PENDING,
            ]

            already_requested = (
                ReturnRequestItem.objects
                .filter(
                    order_item=self.order_item,
                    return_request__status__in=active_statuses,
                )
                .exclude(pk=self.pk)
                .aggregate(total=Sum("quantity"))["total"]
                or 0
            )

            remaining = self.order_item.quantity - already_requested

            if self.quantity > remaining:
                raise ValidationError({
                    "quantity": f"Only {remaining} unit(s) remain available for a return."
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_item.product_name} x {self.quantity}"


class ReturnEvidence(models.Model):

    return_request = models.ForeignKey(
        ReturnRequest,
        on_delete=models.CASCADE,
        related_name="evidence",
    )

    image = models.ImageField(upload_to="returns/evidence/%Y/%m/")

    caption = models.CharField(max_length=200, blank=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Evidence for {self.return_request.reference}"


class ReturnStatusHistory(models.Model):

    return_request = models.ForeignKey(
        ReturnRequest,
        on_delete=models.CASCADE,
        related_name="status_history",
    )

    previous_status = models.CharField(max_length=20, blank=True)

    new_status = models.CharField(max_length=20)

    note = models.TextField(blank=True)

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]