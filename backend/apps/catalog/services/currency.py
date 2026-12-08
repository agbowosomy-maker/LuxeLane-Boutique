import requests

from decouple import config
from decimal import Decimal, ROUND_HALF_UP


def get_usd_to_ngn_rate():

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

    return Decimal(str(rate))


def convert_to_ngn(amount, currency, exchange_rate=None):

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