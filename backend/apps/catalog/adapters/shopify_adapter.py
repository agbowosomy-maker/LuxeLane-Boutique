import requests

from .base import BaseCatalogAdapter


class ShopifyAdapter(BaseCatalogAdapter):

    source_name = "shopify"

    def __init__(self, store_domain):

        self.store_domain = store_domain.rstrip("/")

    def fetch_products(self):

        url = f"{self.store_domain}/products.json"

        response = requests.get(
            url,
            timeout=30,
            headers={
                "Accept": "application/json"
            }
        )

        response.raise_for_status()

        payload = response.json()

        products = payload.get("products", [])

        normalised = []

        for item in products:

            images = [
                image.get("src")
                for image in item.get("images", [])
                if image.get("src")
            ]

            # 1. Store the raw variants first
            raw_variants = item.get("variants", [])
            
            variants = []

            # 2. Build the normalised variants
            for variant in raw_variants:

                variants.append({
                    "sku": variant.get("sku"),
                    "size": variant.get("option1") or "",
                    "colour": variant.get("option2") or "",
                    "shade": variant.get("option3") or "",
                    "stock": variant.get("inventory_quantity") or 0,
                })

            normalised.append({
                "external_source": self.source_name,
                "external_id": str(item["id"]),
                "name": item.get("title", ""),
                "brand": item.get("vendor") or "Unknown Brand",
                "category": item.get("product_type") or "Uncategorised",
                "description": item.get("body_html") or "",
                # 3. Pull the price from the raw variants list
                "price": (
                    raw_variants[0].get("price", "0")
                    if raw_variants else "0"
                ),
                "currency": "USD",
                "product_type": "CLOTHING",
                "images": images,
                "variants": variants,
            })

        return normalised