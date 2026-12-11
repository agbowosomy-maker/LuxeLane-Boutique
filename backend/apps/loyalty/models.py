from django.conf import settings
from django.db import models
from django.db.models import Q


class LoyaltyAccount(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="loyalty_account",
    )

    points_balance = models.PositiveIntegerField(default=0)

    lifetime_points_earned = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} — {self.points_balance} points"


class LoyaltyTransaction(models.Model):

    class TransactionType(models.TextChoices):
        EARNED = "EARNED", "Points earned"
        REDEEMED = "REDEEMED", "Points redeemed"
        ADJUSTED = "ADJUSTED", "Manual adjustment"
        REFUNDED = "REFUNDED", "Points reversed"

    account = models.ForeignKey(
        LoyaltyAccount,
        on_delete=models.PROTECT,
        related_name="transactions",
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
    )

    points = models.IntegerField()

    description = models.CharField(max_length=255)

    order_reference = models.CharField(
        max_length=100,
        blank=True,
    )

    idempotency_key = models.CharField(
        max_length=120,
        unique=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=~Q(points=0),
                name="loyalty_transaction_points_nonzero",
            ),
        ]

    def __str__(self):
        return (
            f"{self.transaction_type}: "
            f"{self.points} points"
        )