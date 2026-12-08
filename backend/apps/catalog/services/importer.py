from decimal import Decimal
from django.db import transaction
from django.utils.text import slugify

from apps.catalog.models import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
)

from .currency import convert_to_ngn


VALID_PRODUCT_TYPES = {
    "CLOTHING",
    "FOOTWEAR",
    "BAGS",
    "ACCESSORIES",
    "BEAUTY",
}


def create_unique_slug(model, name):

    base_slug = slugify(name) or "product"

    slug = base_slug
    counter = 1

    while model.objects.filter(slug=slug).exists():

        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug


def import_product(data, exchange_rate=None):

    source = data["external_source"]
    external_id = str(data["external_id"])

    name = data["name"].strip()

    if not name:
        raise ValueError("Product name is required.")

    product_type = data["product_type"].upper()

    if product_type not in VALID_PRODUCT_TYPES:
        raise ValueError(
            f"Unsupported product type: {product_type}"
        )

    brand, _ = Brand.objects.get_or_create(
        name=data["brand"].strip(),
        defaults={
            "slug": create_unique_slug(
                Brand,
                data["brand"]
            ),
            "is_active": True,
        }
    )

    category, _ = Category.objects.get_or_create(
        name=data["category"].strip(),
        defaults={
            "slug": create_unique_slug(
                Category,
                data["category"]
            ),
            "is_active": True,
        }
    )

    price = convert_to_ngn(
        data["price"],
        data.get("currency", "NGN"),
        exchange_rate=exchange_rate
    )

    with transaction.atomic():

        product, created = Product.objects.update_or_create(
            external_source=source,
            external_id=external_id,

            defaults={
                "brand": brand,
                "category": category,
                "name": name,
                "slug": (
                    Product.objects.filter(
                        external_source=source,
                        external_id=external_id
                    ).values_list("slug", flat=True).first()
                    or create_unique_slug(Product, name)
                ),
                "description": data.get("description", ""),
                "product_type": product_type,
                "price": price,
                "is_active": True,
                # --- NEW FIELDS ADDED HERE ---
                "model_fit_note": data.get("model_fit_note", ""),
                "care_or_ingredients": data.get("care_or_ingredients", ""),
                "occasion_tag": data.get("occasion_tag", ""),
            }
        )

        for image_url in data.get("images", []):

            if not image_url:
                continue

            ProductImage.objects.get_or_create(
                product=product,
                image_url=image_url,
                defaults={
                    "alt_text": name,
                    "is_primary": (
                        not product.images.filter(
                            is_primary=True
                        ).exists()
                    ),
                }
            )

        for variant_data in data.get("variants", []):

            sku = (variant_data.get("sku") or "").strip()

            if not sku:
                continue

            stock = int(variant_data.get("stock", 0))

            if stock < 0:
                raise ValueError(
                    f"Negative stock is invalid for SKU {sku}."
                )

            shade = variant_data.get("shade", "")
            colour = variant_data.get("colour", "")

            variant_type = (
                "SHADE"
                if product_type == "BEAUTY"
                else (
                    "SIZE"
                    if variant_data.get("size")
                    else "COLOR"
                )
            )

            ProductVariant.objects.update_or_create(
                sku=sku,

                defaults={
                    "product": product,
                    "variant_type": variant_type,
                    "size": variant_data.get("size", ""),
                    "colour": colour,
                    "shade": shade,
                    "color_or_shade_name": (
                        shade or colour
                    ),
                    "hex_code": variant_data.get("hex_code", ""),
                    "undertone": variant_data.get("undertone", ""),
                    "stock_quantity": stock,
                    "is_active": True,
                }
            )

        return {
            "product": product,
            "created": created,
        }


def import_products(records, exchange_rate=None):

    needs_usd = any(
        record.get("currency", "NGN").upper() == "USD"
        for record in records
    )

    if needs_usd and exchange_rate is None:
        from .currency import get_usd_to_ngn_rate
        exchange_rate = get_usd_to_ngn_rate()

    results = {
        "created": 0,
        "updated": 0,
        "failed": 0,
        "errors": [],
    }

    for index, record in enumerate(records, start=1):

        try:

            result = import_product(
                record,
                exchange_rate=exchange_rate
            )

            if result["created"]:
                results["created"] += 1
            else:
                results["updated"] += 1

        except Exception as exc:

            results["failed"] += 1

            results["errors"].append({
                "row": index,
                "external_id": record.get("external_id"),
                "error": str(exc),
            })

    return results