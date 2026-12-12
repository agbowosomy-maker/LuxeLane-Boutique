from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.catalog.models import (
    Brand,
    Category,
    Product,
    ProductVariant,
    InventoryAdjustment,
)

User = get_user_model()


class AdminInventoryAPITests(APITestCase):
    def setUp(self):
        # 1. Create Users
        self.admin = User.objects.create_superuser(
            email="admin@example.com", password="password123"
        )
        self.customer = User.objects.create_user(
            email="customer@example.com", password="password123"
        )

        # 2. Create Catalogue Data
        self.brand = Brand.objects.create(name="Test Brand", slug="test-brand")
        self.category = Category.objects.create(name="Test Category", slug="test-category")
        self.product = Product.objects.create(
            brand=self.brand,
            category=self.category,
            name="Test Product",
            slug="test-product",
            product_type=Product.ProductType.CLOTHING,
            price=1000,
        )
        self.variant = ProductVariant.objects.create(
            product=self.product,
            sku="TEST-SKU-001",
            stock_quantity=50,
            variant_type=ProductVariant.VariantType.SIZE,
            size="M",
        )

        # URLs
        self.summary_url = reverse("admin-inventory-summary")
        self.low_stock_url = reverse("admin-low-stock")
        self.update_stock_url = reverse("admin-stock-update", kwargs={"variant_id": self.variant.id})

    # ---------------------------------------------------------
    # PERMISSION TESTS
    # ---------------------------------------------------------

    def test_customer_cannot_access_inventory_endpoints(self):
        self.client.force_authenticate(user=self.customer)
        
        response = self.client.get(self.summary_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        response = self.client.get(self.low_stock_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        response = self.client.patch(self.update_stock_url, {"stock_quantity": 10})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_cannot_access_inventory(self):
        response = self.client.get(self.summary_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # ---------------------------------------------------------
    # STOCK UPDATE TESTS
    # ---------------------------------------------------------

    def test_admin_can_update_stock_and_logs_adjustment(self):
        self.client.force_authenticate(user=self.admin)
        
        # We start with 50 items, update to 30
        response = self.client.patch(self.update_stock_url, {"stock_quantity": 30})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["previous_quantity"], 50)
        self.assertEqual(response.data["stock_quantity"], 30)

        # Verify the DB changed
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 30)

        # Verify the history log was created
        log = InventoryAdjustment.objects.first()
        self.assertIsNotNone(log)
        self.assertEqual(log.changed_by, self.admin)
        self.assertEqual(log.previous_quantity, 50)
        self.assertEqual(log.new_quantity, 30)

    def test_admin_cannot_set_negative_stock(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(self.update_stock_url, {"stock_quantity": -5})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_no_log_created_if_stock_is_unchanged(self):
        self.client.force_authenticate(user=self.admin)
        
        # Update to the exact same value (50)
        response = self.client.patch(self.update_stock_url, {"stock_quantity": 50})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # No log should be created because nothing changed
        self.assertEqual(InventoryAdjustment.objects.count(), 0)

    # ---------------------------------------------------------
    # LOW STOCK & SUMMARY TESTS
    # ---------------------------------------------------------

    def test_low_stock_endpoint_returns_correct_variants(self):
        self.client.force_authenticate(user=self.admin)
        
        # 1. High stock variant (should not appear)
        ProductVariant.objects.create(
            product=self.product, sku="HIGH-STOCK", stock_quantity=100
        )
        
        # 2. Low stock variant (should appear)
        low_variant = ProductVariant.objects.create(
            product=self.product, sku="LOW-STOCK", stock_quantity=2
        )

        response = self.client.get(self.low_stock_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that the endpoint returns the low-stock variant
        returned_skus = [item["sku"] for item in response.data]
        self.assertIn("LOW-STOCK", returned_skus)
        self.assertNotIn("HIGH-STOCK", returned_skus)

    def test_inventory_summary(self):
        self.client.force_authenticate(user=self.admin)
        
        # Create an out-of-stock variant
        ProductVariant.objects.create(
            product=self.product, sku="OOS-STOCK", stock_quantity=0
        )
        
        response = self.client.get(self.summary_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("total_variants", response.data)
        self.assertIn("out_of_stock_variants", response.data)
        self.assertIn("low_stock_variants", response.data)