import csv
import io

from decimal import Decimal, InvalidOperation
from django.db import transaction

from apps.catalog.models import Brand, Category, Product


REQUIRED_COLUMNS = {
    "name",
    "description",
    "price",
    "brand",
    "category",
}


def parse_product_csv(uploaded_file):
    """
    Parses and validates the CSV file, returning a list of clean rows
    and a list of errors.
    """
    if uploaded_file.size > 5 * 1024 * 1024:
        raise ValueError("CSV file must not exceed 5 MB.")

    try:
        content = uploaded_file.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("CSV must use UTF-8 encoding.")

    reader = csv.DictReader(io.StringIO(content))

    if not reader.fieldnames:
        raise ValueError("The CSV file is empty.")

    missing = REQUIRED_COLUMNS - set(reader.fieldnames)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))

    rows = []
    errors = []

    for line_number, row in enumerate(reader, start=2):
        try:
            name = (row.get("name") or "").strip()
            description = (row.get("description") or "").strip()

            if not name:
                raise ValueError("Product name is required.")

            price = Decimal((row.get("price") or "").strip())
            if not price.is_finite() or price < 0:
                raise ValueError("Price must be a valid non-negative amount.")

            compare_at = (row.get("compare_at_price") or "").strip()
            compare_at_price = Decimal(compare_at) if compare_at else None
            if compare_at_price is not None:
                if not compare_at_price.is_finite() or compare_at_price < 0:
                    raise ValueError("Compare-at price must be non-negative.")

            rows.append({
                "name": name,
                "description": description,
                "price": price,
                "compare_at_price": compare_at_price,
                "brand": (row.get("brand") or "").strip(),
                "category": (row.get("category") or "").strip(),
                "external_source": (row.get("external_source") or "manual").strip(),
                "external_id": (row.get("external_id") or "").strip(),
            })

        except (ValueError, InvalidOperation) as error:
            errors.append({
                "line": line_number,
                "error": str(error),
            })

    return {
        "rows": rows,
        "errors": errors,
        "valid_count": len(rows),
        "invalid_count": len(errors),
    }


def validate_product_csv(uploaded_file):
    """
    Used by the preview endpoint. Returns summary without saving.
    """
    result = parse_product_csv(uploaded_file)
    return {
        "valid_count": result["valid_count"],
        "invalid_count": result["invalid_count"],
        "errors": result["errors"],
    }


@transaction.atomic
def execute_product_csv_import(uploaded_file):
    """
    Executes the import. Creates Brands and Categories if they don't exist.
    Uses external_id to prevent duplicate products.
    """
    result = parse_product_csv(uploaded_file)
    rows = result["rows"]
    errors = result["errors"]

    imported_count = 0
    failed_count = len(errors)

    for row in rows:
        try:
            # 1. Resolve or create the Brand
            brand_name = row["brand"] or "Unbranded"
            brand, _ = Brand.objects.get_or_create(
                name=brand_name,
                defaults={"slug": brand_name.lower().replace(" ", "-")}
            )

            # 2. Resolve or create the Category
            category_name = row["category"] or "Uncategorised"
            category, _ = Category.objects.get_or_create(
                name=category_name,
                defaults={"slug": category_name.lower().replace(" ", "-")}
            )

            # 3. Create or Update the Product (using external_id to avoid duplicates)
            if row["external_id"]:
                product, created = Product.objects.update_or_create(
                    external_source=row["external_source"],
                    external_id=row["external_id"],
                    defaults={
                        "name": row["name"],
                        "description": row["description"],
                        "price": row["price"],
                        "compare_at_price": row["compare_at_price"],
                        "brand": brand,
                        "category": category,
                        # Default product_type if not in CSV
                        "product_type": Product.ProductType.CLOTHING,
                        # Auto-generate slug
                        "slug": row["name"].lower().replace(" ", "-") + f"-{row['external_id']}"[:10],
                    }
                )
            else:
                # Fallback if no external_id provided (might create duplicates on re-upload)
                product = Product.objects.create(
                    name=row["name"],
                    description=row["description"],
                    price=row["price"],
                    compare_at_price=row["compare_at_price"],
                    brand=brand,
                    category=category,
                    product_type=Product.ProductType.CLOTHING,
                    slug=row["name"].lower().replace(" ", "-"),
                )

            imported_count += 1

        except Exception as e:
            failed_count += 1
            errors.append({
                "line": "Unknown",
                "error": f"Failed to save {row['name']}: {str(e)}"
            })

    return {
        "imported_count": imported_count,
        "failed_count": failed_count,
        "errors": errors,
    }