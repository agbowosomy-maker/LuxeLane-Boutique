import requests

from decouple import config

from .base import BaseCatalogAdapter


class BeautyAdapter(BaseCatalogAdapter):

    source_name = "beauty"

    def __init__(self):

        self.endpoint = config("BEAUTY_API_ENDPOINT", default="")
        self.api_key = config("RAPIDAPI_KEY", default="")
        self.api_host = config("BEAUTY_RAPIDAPI_HOST", default="")

        if not self.endpoint:
            raise ValueError(
                "BEAUTY_API_ENDPOINT is not configured."
            )

        if not self.api_key or not self.api_host:
            raise ValueError(
                "Beauty API credentials are not configured."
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

            variants = []

            for shade in item.get("shades", []):

                variants.append({
                    "sku": shade.get("sku"),
                    "shade": shade.get("name", ""),
                    "colour": shade.get("name", ""),
                    "hex_code": shade.get("hex_code", ""),
                    "undertone": shade.get("undertone", ""),
                    "stock": shade.get("stock", 0),
                })

            normalised.append({
                "external_source": self.source_name,
                "external_id": str(item.get("id")),
                "name": item.get("name", ""),
                "brand": item.get("brand", "Unknown Brand"),
                "category": item.get("category", "Makeup"),
                "description": item.get("description", ""),
                "price": str(item.get("price", 0)),
                "currency": item.get("currency", "USD"),
                "product_type": "BEAUTY",
                "images": item.get("images", []),
                "variants": variants,
            })

        return normalised