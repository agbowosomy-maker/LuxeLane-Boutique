from decimal import Decimal, ROUND_DOWN

from django.conf import settings
from django.db import transaction

from .models import LoyaltyAccount, LoyaltyTransaction


def get_or_create_loyalty_account(user):
    account, _ = LoyaltyAccount.objects.get_or_create(
        user=user
    )
    return account


def calculate_points_discount(user, points, eligible_subtotal):
    if not user or not user.is_authenticated:
        return Decimal("0.00")

    account = get_or_create_loyalty_account(user)

    if points < 0 or points > account.points_balance:
        raise ValueError("You do not have enough reward points.")

    point_value = Decimal(
        str(settings.LOYALTY_POINT_VALUE_NGN)
    )

    maximum_percent = Decimal(
        str(settings.LOYALTY_MAX_REDEMPTION_PERCENT)
    )

    requested_discount = Decimal(points) * point_value

    maximum_discount = (
        Decimal(str(eligible_subtotal))
        * maximum_percent
        / Decimal("100")
    )

    if requested_discount > maximum_discount:
        raise ValueError(
            "The requested points exceed the maximum "
            "redemption allowed for this order."
        )

    return requested_discount.quantize(
        Decimal("0.01"),
        rounding=ROUND_DOWN,
    )


@transaction.atomic
def award_points(
    user,
    eligible_amount,
    order_reference,
):
    account = LoyaltyAccount.objects.select_for_update().get(
        user=user
    )

    idempotency_key = f"earned:{order_reference}"

    existing = LoyaltyTransaction.objects.filter(
        idempotency_key=idempotency_key
    ).first()

    if existing:
        return account

    rate = Decimal(
        str(settings.LOYALTY_POINTS_PER_NAIRA)
    )

    points = int(
        Decimal(str(eligible_amount)) * rate
    )

    if points <= 0:
        return account

    account.points_balance += points
    account.lifetime_points_earned += points

    account.save(update_fields=[
        "points_balance",
        "lifetime_points_earned",
        "updated_at",
    ])

    LoyaltyTransaction.objects.create(
        account=account,
        transaction_type=LoyaltyTransaction.TransactionType.EARNED,
        points=points,
        description="Points earned from a completed purchase.",
        order_reference=order_reference,
        idempotency_key=idempotency_key,
    )

    return account


@transaction.atomic
def redeem_points(
    user,
    points,
    order_reference,
):
    account = LoyaltyAccount.objects.select_for_update().get(
        user=user
    )

    idempotency_key = f"redeemed:{order_reference}"

    existing = LoyaltyTransaction.objects.filter(
        idempotency_key=idempotency_key
    ).first()

    if existing:
        return account

    if points <= 0:
        return account

    if points > account.points_balance:
        raise ValueError("Insufficient loyalty points.")

    account.points_balance -= points

    account.save(update_fields=[
        "points_balance",
        "updated_at",
    ])

    LoyaltyTransaction.objects.create(
        account=account,
        transaction_type=LoyaltyTransaction.TransactionType.REDEEMED,
        points=-points,
        description="Points redeemed on a completed purchase.",
        order_reference=order_reference,
        idempotency_key=idempotency_key,
    )

    return account