from django.test import TestCase
from django.db import IntegrityError, transaction

from .models import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
)


class CatalogueModelTests(TestCase):

    def setUp(self):
        self.brand = Brand.objects.create(
            name="Nike",
            slug="nike"
        )

        self.category = Category.objects.create(
            name="Trainers",
            slug="trainers"
        )

        self.product = Product.objects.create(
            brand=self.brand,
            category=self.category,
            name="Nike Air Max",
            slug="nike-air-max",
            product_type=Product.ProductType.FOOTWEAR,
            price="85000.00"
        )

    def test_brand_can_be_created(self):
        self.assertEqual(
            self.brand.name,
            "Nike"
        )

    def test_category_can_be_created(self):
        self.assertEqual(
            self.category.name,
            "Trainers"
        )

    def test_product_belongs_to_brand(self):
        self.assertEqual(
            self.product.brand,
            self.brand
        )

    def test_product_belongs_to_category(self):
        self.assertEqual(
            self.product.category,
            self.category
        )

    def test_product_price_is_decimal(self):
        self.assertEqual(
            str(self.product.price),
            "85000.00"
        )

    def test_product_can_have_multiple_variants(self):
        ProductVariant.objects.create(
            product=self.product,
            sku="AIRMAX-38",
            size="38",
            stock_quantity=5
        )

        ProductVariant.objects.create(
            product=self.product,
            sku="AIRMAX-39",
            size="39",
            stock_quantity=8
        )

        self.assertEqual(
            self.product.variants.count(),
            2
        )

    def test_product_can_have_multiple_images(self):
        ProductImage.objects.create(
            product=self.product,
            image_url="https://example.com/image1.jpg"
        )

        ProductImage.objects.create(
            product=self.product,
            image_url="https://example.com/image2.jpg"
        )

        self.assertEqual(
            self.product.images.count(),
            2
        )

    def test_product_variant_has_zero_stock_by_default(self):
        variant = ProductVariant.objects.create(
            product=self.product,
            sku="AIRMAX-40"
        )

        self.assertEqual(
            variant.stock_quantity,
            0
        )

    def test_category_can_have_subcategories(self):
        subcategory = Category.objects.create(
            name="Running Trainers",
            slug="running-trainers",
            parent=self.category
        )

        self.assertEqual(
            subcategory.parent,
            self.category
        )

        self.assertEqual(
            self.category.children.count(),
            1
        )

    def test_negative_product_price_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Product.objects.create(
                    brand=self.brand,
                    category=self.category,
                    name="Invalid Product",
                    slug="invalid-product",
                    product_type=Product.ProductType.CLOTHING,
                    price="-100.00"
                )

    def test_negative_variant_stock_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                ProductVariant.objects.create(
                    product=self.product,
                    sku="INVALID-STOCK",
                    stock_quantity=-1
                )