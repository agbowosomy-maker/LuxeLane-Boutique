import requests

from decouple import config
from decimal import Decimal, ROUND_HALF_UP
from django.core.cache import cache
from django.utils import timezone


def get_usd_to_ngn_rate():
    """
    Fetches the current USD to NGN exchange rate and caches it.
    """
    endpoint = config(
        "EXCHANGE_RATE_API_URL",
        default="https://open.er-api.com/v6/latest/USD"
    )

    response = requests.get(
        endpoint,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    rates = data.get("rates", {})

    rate = rates.get("NGN")

    if rate is None:
        raise ValueError(
            "NGN exchange rate was not returned by the API."
        )

    decimal_rate = Decimal(str(rate))

    # NEW: Store the rate and the timestamp in the cache for the Admin Config API
    cache.set("last_exchange_rate", str(decimal_rate), timeout=86400) # 24 hours
    cache.set("last_exchange_rate_updated_at", timezone.now().isoformat(), timeout=86400)

    return decimal_rate


def convert_to_ngn(amount, currency, exchange_rate=None):
    """
    Converts a price to NGN, applying the configured markup.
    """
    amount = Decimal(str(amount))

    currency = currency.upper()

    if amount < 0:
        raise ValueError("Product prices cannot be negative.")

    if currency == "NGN":
        return amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    if currency != "USD":
        raise ValueError(
            f"Unsupported currency: {currency}"
        )

    if exchange_rate is None:
        exchange_rate = get_usd_to_ngn_rate()

    markup = Decimal(
        str(config("CATALOG_MARKUP_PERCENT", default=20))
    )

    if markup < 0:
        raise ValueError("Markup cannot be negative.")

    converted = (
        amount
        * exchange_rate
        * (Decimal("1") + markup / Decimal("100"))
    )

    return converted.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )