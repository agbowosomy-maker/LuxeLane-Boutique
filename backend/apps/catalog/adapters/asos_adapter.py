import requests

from decouple import config

from .base import BaseCatalogAdapter


class ASOSAdapter(BaseCatalogAdapter):

    source_name = "asos"

    def __init__(self):

        self.endpoint = config("ASOS_API_ENDPOINT", default="")
        self.api_key = config("RAPIDAPI_KEY", default="")
        self.api_host = config("ASOS_RAPIDAPI_HOST", default="")

        if not self.endpoint:
            raise ValueError(
                "ASOS_API_ENDPOINT is not configured."
            )

        if not self.api_key or not self.api_host:
            raise ValueError(
                "ASOS RapidAPI credentials are not configured."
            )

    def fetch_products(self):

        response = requests.get(
            self.endpoint,
            headers={
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": self.api_host,
            },
            timeout=30
        )

        response.raise_for_status()

        payload = response.json()

        items = payload.get("products", [])

        normalised = []

        for item in items:

            normalised.append({
                "external_source": self.source_name,
                "external_id": str(item.get("id")),
                "name": item.get("name", ""),
                "brand": item.get("brand", "ASOS"),
                "category": item.get("category", "Clothing"),
                "description": item.get("description", ""),
                "price": str(item.get("price", 0)),
                "currency": item.get("currency", "USD"),
                "product_type": item.get(
                    "product_type",
                    "CLOTHING"
                ),
                "images": item.get("images", []),
                "variants": item.get("variants", []),
            })

        return normalised