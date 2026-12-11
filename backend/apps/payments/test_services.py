import hashlib
import hmac
from django.conf import settings
from apps.payments.services.paystack import PaystackError

def verify_paystack_webhook_signature(raw_body: bytes, signature: str, timestamp: str):
    """
    Verifies the Paystack webhook signature.
    Format: timestamp + "." + raw_body
    """
    if not signature:
        raise PaystackError("Missing webhook signature.")
    if not timestamp:
        raise PaystackError("Missing webhook timestamp.")

    secret = settings.PAYSTACK_WEBHOOK_SECRET
    if not secret:
        raise PaystackError("Webhook secret is not configured.")

    # Create the payload string as per Paystack docs
    payload_to_sign = f"{timestamp}.".encode("utf-8") + raw_body

    # Compute the HMAC SHA512 signature
    computed_signature = hmac.new(
        secret.encode("utf-8"),
        payload_to_sign,
        hashlib.sha512,
    ).hexdigest()

    # Use compare_digest to prevent timing attacks
    if not hmac.compare_digest(computed_signature, signature):
        raise PaystackError("Invalid webhook signature.")