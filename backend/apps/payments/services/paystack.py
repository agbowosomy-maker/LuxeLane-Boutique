from decimal import Decimal, ROUND_HALF_UP

import requests

from django.conf import settings


class PaystackError(Exception):
    pass


def naira_to_kobo(amount):
    amount = Decimal(str(amount))

    if amount <= Decimal("0"):
        raise PaystackError("Payment amount must be greater than zero.")

    kobo = (amount * Decimal("100")).quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP,
    )

    return int(kobo)


def paystack_headers():
    if not settings.PAYSTACK_SECRET_KEY:
        raise PaystackError("Paystack secret key is not configured.")

    return {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }


def initialise_transaction(payment):
    """
    Initialise a Paystack transaction using the saved Payment record.
    """

    url = (
        f"{settings.PAYSTACK_BASE_URL.rstrip('/')}"
        "/transaction/initialize"
    )

    payload = {
        "email": payment.order.email,
        "amount": naira_to_kobo(payment.amount),
        "currency": "NGN",
        "reference": payment.reference,
        "callback_url": (
            f"{settings.FRONTEND_URL.rstrip('/')}"
            f"/payment/callback"
        ),
        "metadata": {
            "order_reference": str(payment.order.reference),
            "payment_reference": payment.reference,
            "custom_fields": [
                {
                    "display_name": "Order Reference",
                    "variable_name": "order_reference",
                    "value": str(payment.order.reference),
                }
            ],
        },
    }

    try:
        response = requests.post(
            url,
            json=payload,
            headers=paystack_headers(),
            timeout=20,
        )
        response.raise_for_status()
        result = response.json()

    except requests.RequestException as exc:
        raise PaystackError(
            "Unable to connect to Paystack. Please try again."
        ) from exc

    if not result.get("status"):
        raise PaystackError(
            result.get("message", "Paystack could not initialise payment.")
        )

    data = result.get("data", {})

    if not data.get("authorization_url"):
        raise PaystackError("Paystack did not return a checkout URL.")

    return data


def verify_transaction(reference):
    """
    Verify a transaction directly with Paystack.
    """

    url = (
        f"{settings.PAYSTACK_BASE_URL.rstrip('/')}"
        f"/transaction/verify/{reference}"
    )

    try:
        response = requests.get(
            url,
            headers=paystack_headers(),
            timeout=20,
        )
        response.raise_for_status()
        result = response.json()

    except requests.RequestException as exc:
        raise PaystackError(
            "Unable to verify the payment with Paystack."
        ) from exc

    if not result.get("status"):
        raise PaystackError(
            result.get("message", "Paystack verification failed.")
        )

    return result.get("data", {})


# --- NEW: REFUND FUNCTION ---

def refund_transaction(transaction_reference, amount):
    """
    Initiates a refund via Paystack.
    Amount must be in Naira; it is converted to kobo here.
    """
    url = (
        f"{settings.PAYSTACK_BASE_URL.rstrip('/')}"
        "/refund"
    )
    
    # Paystack expects the amount in kobo for refunds
    amount_in_kobo = naira_to_kobo(amount)
    
    payload = {
        "transaction": transaction_reference,
        "amount": amount_in_kobo,
    }

    try:
        response = requests.post(
            url, 
            json=payload, 
            headers=paystack_headers(), 
            timeout=20
        )
        response.raise_for_status()
        result = response.json()

    except requests.RequestException as exc:
        raise PaystackError(
            "Unable to connect to Paystack to process the refund."
        ) from exc

    if not result.get("status"):
        raise PaystackError(
            result.get("message", "Paystack could not process the refund.")
        )

    return result.get("data", {})