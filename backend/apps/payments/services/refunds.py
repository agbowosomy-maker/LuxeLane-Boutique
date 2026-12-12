import requests

from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings


def naira_to_kobo(amount):
    amount = Decimal(str(amount))

    return int(
        (amount * Decimal("100")).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )
    )


def request_paystack_refund(
    transaction_reference,
    amount,
    reason,
):
    if not settings.PAYSTACK_SECRET_KEY:
        raise ValueError(
            "Paystack secret key is not configured."
        )

    payload = {
        "transaction": transaction_reference,
        "amount": naira_to_kobo(amount),
        "merchant_note": reason[:255],
    }

    response = requests.post(
        f"{settings.PAYSTACK_BASE_URL.rstrip('/')}/refund",
        json=payload,
        headers={
            "Authorization": (
                f"Bearer {settings.PAYSTACK_SECRET_KEY}"
            ),
            "Content-Type": "application/json",
        },
        timeout=(5, 30),
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("status"):
        raise ValueError(
            result.get(
                "message",
                "Paystack did not accept the refund request.",
            )
        )

    return result