
import uuid

from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cart",
        null=True,
        blank=True,
    )

    guest_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        null=True,
        blank=True,
    )

    applied_coupon = models.ForeignKey(
        "Coupon",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="carts",
    )

    points_to_redeem = models.PositiveIntegerField(default=0)

    gift_wrap = models.BooleanField(default=False)

    gift_message = models.CharField(
        max_length=300,
        blank=True,
    )

    recovery_email = models.EmailField(
        blank=True,
        default="",
    )

    recovery_email_consent = models.BooleanField(
        default=False,
    )

    recovery_consent_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(user__isnull=False) | Q(guest_token__isnull=False),
                name="cart_must_have_user_or_guest_token",
            ),
        ]

    def __str__(self):
        return f"Cart {self.pk}"


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
        related_name="cart_items",
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.SET_NULL,
        related_name="cart_items",
        null=True,
        blank=True,
    )

    quantity = models.PositiveIntegerField(default=1)

    saved_for_later = models.BooleanField(default=False)

    added_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="cart_item_quantity_at_least_one",
            ),
            models.UniqueConstraint(
                fields=["cart", "product", "variant"],
                condition=Q(saved_for_later=False),
                name="unique_active_cart_product_variant",
            ),
        ]

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


class Coupon(models.Model):

    class DiscountType(models.TextChoices):
        PERCENTAGE = "PERCENTAGE", "Percentage"
        FIXED = "FIXED", "Fixed amount"

    code = models.CharField(
        max_length=40,
        unique=True,
        db_index=True,
    )

    description = models.CharField(
        max_length=255,
        blank=True,
    )

    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
    )

    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )

    minimum_order_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    maximum_discount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    max_uses = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    usage_count = models.PositiveIntegerField(default=0)

    max_uses_per_customer = models.PositiveIntegerField(
        default=1,
    )

    starts_at = models.DateTimeField(
        default=timezone.now,
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(discount_value__gt=0),
                name="coupon_discount_value_positive",
            ),
            models.CheckConstraint(
                condition=(
                    Q(discount_type="PERCENTAGE", discount_value__lte=100)
                    | Q(discount_type="FIXED")
                ),
                name="coupon_percentage_max_100",
            ),
        ]

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code


class CouponRedemption(models.Model):
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.PROTECT,
        related_name="redemptions",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="coupon_redemptions",
        null=True,
        blank=True,
    )

    email = models.EmailField(blank=True)

    order_reference = models.CharField(
        max_length=100,
        blank=True,
    )

    redeemed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["coupon", "user"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["coupon", "order_reference"],
                name="unique_coupon_per_order_reference",
            )
        ]

    def __str__(self):
        identifier = str(self.user) if self.user else self.email
        return f"{identifier} — {self.coupon.code}"


class AbandonedCartLog(models.Model):

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        RECOVERED = "RECOVERED", "Recovered"
        EXPIRED = "EXPIRED", "Expired"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    cart = models.ForeignKey(
        "cart.Cart",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="abandonment_logs",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="abandoned_cart_logs",
    )

    email = models.EmailField(
        blank=True,
        help_text="Snapshot of the email used for recovery.",
    )

    # Historical snapshot of the products in the cart.
    cart_snapshot = models.JSONField(
        default=list,
        blank=True,
    )

    # Historical subtotal at the time the cart was abandoned.
    subtotal_snapshot = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )

    abandoned_at = models.DateTimeField(
        default=timezone.now,
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    first_reminder_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    second_reminder_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    recovery_email_sent_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    recovered_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self):
        return f"Abandoned Log {self.id} - {self.status}"
