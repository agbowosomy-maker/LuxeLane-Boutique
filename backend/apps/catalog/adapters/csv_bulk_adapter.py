
import csv

from .base import BaseCatalogAdapter


class CSVBulkAdapter(BaseCatalogAdapter):

    source_name = "csv"

    REQUIRED_COLUMNS = {
        "external_id",
        "name",
        "brand",
        "category",
        "product_type",
        "price",
    }

    def __init__(self, file_path):

        self.file_path = file_path

    def fetch_products(self):

        products = []

        with open(
            self.file_path,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:

            reader = csv.DictReader(csv_file)

            if not reader.fieldnames:
                raise ValueError(
                    "The CSV file is empty or has no headers."
                )

            missing = (
                self.REQUIRED_COLUMNS
                - set(reader.fieldnames)
            )

            if missing:
                raise ValueError(
                    f"Missing CSV columns: {', '.join(sorted(missing))}"
                )

            for row_number, row in enumerate(reader, start=2):

                external_id = (row.get("external_id") or "").strip()
                name = (row.get("name") or "").strip()
                brand = (row.get("brand") or "").strip()
                category = (row.get("category") or "").strip()

                if not all([
                    external_id,
                    name,
                    brand,
                    category,
                ]):
                    raise ValueError(
                        f"Missing required value on CSV row {row_number}."
                    )

                image_url = (row.get("image_url") or "").strip()

                images = (
                    [image_url]
                    if image_url else []
                )

                variants = []

                sku = (row.get("sku") or "").strip()

                if sku:

                    variants.append({
                        "sku": sku,
                        "size": (row.get("size") or "").strip(),
                        "colour": (row.get("colour") or "").strip(),
                        "shade": (row.get("shade") or "").strip(),
                        "hex_code": (row.get("hex_code") or "").strip(),
                        "undertone": (row.get("undertone") or "").strip(),
                        "stock": row.get("stock") or 0,
                    })

                products.append({
                    "external_source": self.source_name,
                    "external_id": external_id,
                    "name": name,
                    "brand": brand,
                    "category": category,
                    "description": row.get("description", ""),
                    "price": row["price"],
                    "currency": row.get("currency") or "NGN",
                    "product_type": row["product_type"].upper(),
                    "images": images,
                    "variants": variants,
                })

        return products
