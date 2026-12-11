
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Order(models.Model):

    class Status(models.TextChoices):
        PENDING_PAYMENT = "PENDING_PAYMENT", "Pending Payment"
        PROCESSING = "PROCESSING", "Processing"
        CONFIRMED = "CONFIRMED", "Confirmed"
        SHIPPED = "SHIPPED", "Shipped"
        DELIVERED = "DELIVERED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"
        REFUNDED = "REFUNDED", "Refunded"

    class PaymentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        FAILED = "FAILED", "Failed"
        REFUNDED = "REFUNDED", "Refunded"

    class DeliveryMethod(models.TextChoices):
        STANDARD = "STANDARD", "Standard Delivery"
        EXPRESS = "EXPRESS", "Express Delivery"
        PICKUP = "PICKUP", "Store Pickup"

    reference = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )

    email = models.EmailField()
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)

    # Delivery address
    state = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    street_address = models.CharField(max_length=255, blank=True)
    landmark = models.CharField(max_length=255, blank=True)

    delivery_method = models.CharField(
        max_length=20,
        choices=DeliveryMethod.choices,
    )

    pickup_location = models.CharField(
        max_length=150,
        blank=True,
    )

    delivery_instructions = models.TextField(blank=True)

    # Financial snapshots
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    coupon_code = models.CharField(max_length=50, blank=True)
    coupon_discount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    points_redeemed = models.PositiveIntegerField(default=0)
    points_discount = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    gift_wrap = models.BooleanField(default=False)
    gift_message = models.CharField(max_length=300, blank=True)
    gift_wrap_fee = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    delivery_fee = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    total = models.DecimalField(max_digits=12, decimal_places=2)

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING_PAYMENT,
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )

    customer_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email", "created_at"]),
            models.Index(fields=["status", "payment_status"]),
        ]

    def __str__(self):
        return f"Order {self.reference}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )

    # Product snapshots
    product_name = models.CharField(max_length=255)
    brand_name = models.CharField(max_length=150, blank=True)
    sku = models.CharField(max_length=100, blank=True)
    variant_description = models.CharField(max_length=255, blank=True)

    unit_price_at_purchase = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    quantity = models.PositiveIntegerField()
    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
