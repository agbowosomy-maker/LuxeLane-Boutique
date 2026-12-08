import copy
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.test import TestCase
from django.db import IntegrityError, transaction

from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
)
from .services.importer import (
    import_product,
    import_products,
)

User = get_user_model()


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


class CatalogImportTests(TestCase):

    def setUp(self):
        self.record = {
            "external_source": "csv",
            "external_id": "TEST-001",
            "name": "Test Trainer",
            "brand": "Test Brand",
            "category": "Trainers",
            "description": "A test product.",
            "product_type": "FOOTWEAR",
            "price": "120",
            "currency": "USD",
            "images": [
                "https://example.com/trainer.jpg"
            ],
            "variants": [
                {
                    "sku": "TEST-SKU-1",
                    "size": "38",
                    "stock": 10
                }
            ]
        }

    @patch("apps.catalog.services.currency.config", return_value=20)
    @patch("apps.catalog.services.currency.get_usd_to_ngn_rate", return_value=Decimal("1500.00"))
    def test_import_product_creates_product_and_variants(self, mock_rate, mock_config):
        result = import_product(self.record, exchange_rate=Decimal("1500.00"))
        
        self.assertTrue(result["created"])
        
        product = result["product"]
        self.assertEqual(product.name, "Test Trainer")
        self.assertEqual(product.price, Decimal("216000.00"))
        
        self.assertTrue(Brand.objects.filter(name="Test Brand").exists())
        self.assertTrue(Category.objects.filter(name="Trainers").exists())
        
        self.assertEqual(product.images.count(), 1)
        
        variant = product.variants.first()
        self.assertEqual(variant.sku, "TEST-SKU-1")
        self.assertEqual(variant.size, "38")
        self.assertEqual(variant.stock_quantity, 10)

    def test_import_products_bulk_returns_success(self):
        # Create a deep copy so the second record can be modified independently
        record_two = copy.deepcopy(self.record)
        
        records = [self.record, record_two]
        records[1]["external_id"] = "TEST-002"
        records[1]["variants"][0]["sku"] = "TEST-SKU-2"
        
        results = import_products(records, exchange_rate=Decimal("1500.00"))
        
        self.assertEqual(results["created"], 2)
        self.assertEqual(results["updated"], 0)
        self.assertEqual(results["failed"], 0)
        self.assertEqual(len(results["errors"]), 0)


class CatalogAPITests(APITestCase):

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

        self.customer = User.objects.create_user(
            email="catalogcustomer@example.com",
            password="StrongPassword123!"
        )

        self.admin = User.objects.create_user(
            email="catalogadmin@example.com",
            password="StrongPassword123!",
            role="ADMIN",
            is_staff=True
        )

    def test_public_user_can_list_products(self):
        response = self.client.get(
            reverse("product-list")
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_public_user_can_view_product_details(self):
        response = self.client.get(
            reverse(
                "product-detail",
                kwargs={"slug": "nike-air-max"}
            )
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(
            response.data["name"],
            "Nike Air Max"
        )

    def test_public_user_can_list_brands(self):
        response = self.client.get(
            reverse("brand-list")
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_public_user_can_list_categories(self):
        response = self.client.get(
            reverse("category-list")
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_product_search_works(self):
        response = self.client.get(
            reverse("product-list"),
            {"search": "Nike"}
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(
            len(response.data["results"]),
            1
        )

    def test_product_brand_filter_works(self):
        response = self.client.get(
            reverse("product-list"),
            {"brand": "nike"}
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(
            len(response.data["results"]),
            1
        )

    def test_product_category_filter_works(self):
        response = self.client.get(
            reverse("product-list"),
            {"category": "trainers"}
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(
            len(response.data["results"]),
            1
        )

    def test_minimum_price_filter_works(self):
        response = self.client.get(
            reverse("product-list"),
            {"min_price": "80000"}
        )
        self.assertEqual(
            len(response.data["results"]),
            1
        )

    def test_maximum_price_filter_works(self):
        response = self.client.get(
            reverse("product-list"),
            {"max_price": "50000"}
        )
        self.assertEqual(
            len(response.data["results"]),
            0
        )

    def test_customer_cannot_create_product(self):
        self.client.force_authenticate(
            user=self.customer
        )
        response = self.client.post(
            reverse("product-list"),
            {
                "name": "Unauthorised Product",
                "brand_id": self.brand.id,
                "category_id": self.category.id,
                "product_type": "CLOTHING",
                "price": "10000.00",
            },
            format="json"
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_administrator_can_create_product(self):
        self.client.force_authenticate(
            user=self.admin
        )
        response = self.client.post(
            reverse("product-list"),
            {
                "name": "New Test Product",
                "brand_id": self.brand.id,
                "category_id": self.category.id,
                "product_type": "CLOTHING",
                "price": "15000.00",
            },
            format="json"
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertTrue(
            Product.objects.filter(
                slug="new-test-product"
            ).exists()
        )

    def test_inactive_products_are_not_publicly_visible(self):
        self.product.is_active = False
        self.product.save()

        response = self.client.get(
            reverse("product-list")
        )
        self.assertEqual(
            len(response.data["results"]),
            0
        )