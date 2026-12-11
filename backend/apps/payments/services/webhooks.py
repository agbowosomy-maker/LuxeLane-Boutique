import hashlib
import hmac
import json
import time
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from apps.payments.services.paystack import (
    naira_to_kobo,
    PaystackError,
)
from apps.payments.services.fulfilment import (
    verify_payment_data,
    PaymentVerificationError,
)
from apps.payments.services.webhooks import (
    verify_paystack_webhook_signature,
)


class NairaConversionTests(SimpleTestCase):
    def test_converts_naira_to_kobo(self):
        self.assertEqual(
            naira_to_kobo(Decimal("2500.00")),
            250000,
        )

    def test_converts_decimal_amount(self):
        self.assertEqual(
            naira_to_kobo(Decimal("1250.50")),
            125050,
        )


@override_settings(
    PAYSTACK_WEBHOOK_SECRET="whsec_test_secret",
    PAYSTACK_SECRET_KEY="sk_test_secret",
)
class WebhookSignatureTests(SimpleTestCase):
    def setUp(self):
        self.timestamp = int(time.time())
        self.secret = "whsec_test_secret"
        self.payload_dict = {
            "event": "charge.success",
            "data": {"reference": "test_ref_123"},
        }
        self.raw_body = json.dumps(self.payload_dict).encode("utf-8")

    def _generate_new_signature_header(self, timestamp, raw_body, secret, key_id=""):
        """Generates the new Paystack-Signature header format."""
        message = str(timestamp).encode("utf-8") + b"." + raw_body
        expected = hmac.new(
            secret.encode("utf-8"),
            message,
            hashlib.sha512,
        ).hexdigest()
        
        # Format: t=timestamp,v1=signature (or v1=keyid:signature)
        signature_value = f"{key_id}:{expected}" if key_id else expected
        return f"t={timestamp},v1={signature_value}"

    def test_valid_new_signature(self):
        """Test that a valid new-format signature passes."""
        header = self._generate_new_signature_header(
            self.timestamp, self.raw_body, self.secret
        )
        
        self.assertTrue(
            verify_paystack_webhook_signature(
                raw_body=self.raw_body,
                headers={"Paystack-Signature": header},
            )
        )

    def test_valid_new_signature_with_key_id(self):
        """Test new signature format with a key ID prefix."""
        header = self._generate_new_signature_header(
            self.timestamp, self.raw_body, self.secret, key_id="whsec_key_id"
        )
        
        self.assertTrue(
            verify_paystack_webhook_signature(
                raw_body=self.raw_body,
                headers={"Paystack-Signature": header},
            )
        )

    def test_expired_timestamp(self):
        """Test that a timestamp older than 5 minutes is rejected."""
        old_timestamp = self.timestamp - 301
        header = self._generate_new_signature_header(
            old_timestamp, self.raw_body, self.secret
        )
        
        self.assertFalse(
            verify_paystack_webhook_signature(
                raw_body=self.raw_body,
                headers={"Paystack-Signature": header},
            )
        )

    def test_invalid_new_signature(self):
        """Test that a tampered new-format signature is rejected."""
        header = f"t={self.timestamp},v1=invalid_signature_hex"
        
        self.assertFalse(
            verify_paystack_webhook_signature(
                raw_body=self.raw_body,
                headers={"Paystack-Signature": header},
            )
        )

    def test_missing_webhook_secret(self):
        """Test that missing webhook secret rejects new signatures."""
        with self.settings(PAYSTACK_WEBHOOK_SECRET=None):
            header = self._generate_new_signature_header(
                self.timestamp, self.raw_body, self.secret
            )
            
            self.assertFalse(
                verify_paystack_webhook_signature(
                    raw_body=self.raw_body,
                    headers={"Paystack-Signature": header},
                )
            )

    def test_valid_legacy_signature(self):
        """Test backwards compatibility with the legacy X-Paystack-Signature."""
        legacy_secret = "sk_test_secret"
        expected = hmac.new(
            legacy_secret.encode("utf-8"),
            self.raw_body,
            hashlib.sha512,
        ).hexdigest()
        
        self.assertTrue(
            verify_paystack_webhook_signature(
                raw_body=self.raw_body,
                headers={"X-Paystack-Signature": expected},
            )
        )

    def test_invalid_legacy_signature(self):
        """Test that an invalid legacy signature is rejected."""
        self.assertFalse(
            verify_paystack_webhook_signature(
                raw_body=self.raw_body,
                headers={"X-Paystack-Signature": "invalid_hex"},
            )
        )