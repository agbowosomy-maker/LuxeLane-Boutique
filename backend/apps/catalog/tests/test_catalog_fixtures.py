
from django.conf import settings
from django.test import TestCase

from apps.catalog.models import (
    Product,
    ProductImage,
    ProductVariant,
)


class CatalogFixtureTests(TestCase):
    fixtures = [
        "sample_categories.json",
        "sample_products.json",
    ]

    def test_product_has_multiple_variants(self):
        product = Product.objects.get(
            slug="multi-variant-dress"
        )

        self.assertEqual(product.variants.count(), 2)

    def test_product_can_have_no_variants(self):
        product = Product.objects.get(
            slug="product-without-variants"
        )

        self.assertEqual(product.variants.count(), 0)

    def test_out_of_stock_variant_is_available_in_fixture(self):
        variant = ProductVariant.objects.get(
            sku="TEST-OOS-VARIANT"
        )

        self.assertEqual(variant.stock_quantity, 0)

    def test_inactive_product_is_present(self):
        product = Product.objects.get(
            slug="inactive-product"
        )

        self.assertFalse(product.is_active)

    def test_sale_price_is_lower_than_compare_at_price(self):
        product = Product.objects.get(
            slug="sale-price-product"
        )

        self.assertIsNotNone(product.compare_at_price)
        self.assertLess(
            product.price,
            product.compare_at_price,
        )

    def test_product_can_have_multiple_images(self):
        product = Product.objects.get(
            slug="product-with-multiple-images"
        )

        self.assertEqual(
            ProductImage.objects.filter(product=product).count(),
            2,
        )

        self.assertEqual(
            ProductImage.objects.filter(
                product=product,
                is_primary=True,
            ).count(),
            1,
        )

    def test_product_can_have_shade_variant(self):
        variant = ProductVariant.objects.get(
            sku="TEST-SHADE-WARM"
        )

        self.assertEqual(
            variant.variant_type,
            ProductVariant.VariantType.SHADE,
        )
        self.assertEqual(variant.shade, "Warm Honey")
        self.assertEqual(variant.undertone, "Warm")

    def test_product_can_have_no_image(self):
        product = Product.objects.get(
            slug="product-without-image"
        )

        self.assertEqual(product.images.count(), 0)

    def test_low_stock_product_is_present(self):
        variant = ProductVariant.objects.get(
            sku="TEST-LOWSTOCK-VARIANT"
        )

        self.assertEqual(variant.stock_quantity, 2)
        self.assertLess(
            variant.stock_quantity,
            settings.LOW_STOCK_THRESHOLD,
        )
