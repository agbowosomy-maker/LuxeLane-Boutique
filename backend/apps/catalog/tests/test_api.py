from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from apps.catalog.models import Brand, Category, Product
from apps.core.tests.helpers import authenticated_client

User = get_user_model()


class CatalogueAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@example.com", password="pwd")
        self.customer = User.objects.create_user(email="cust@example.com", password="pwd")

        self.brand = Brand.objects.create(name="Test Brand", slug="test-brand")
        self.category = Category.objects.create(name="Test Category", slug="test-category")
        
        # Active Product
        self.product = Product.objects.create(
            brand=self.brand,
            category=self.category,
            name="Test Product",
            slug="test-product",
            product_type="CLOTHING",
            price=5000,
            is_active=True,
        )
        
        # Inactive Product
        self.inactive_product = Product.objects.create(
            brand=self.brand,
            category=self.category,
            name="Hidden Product",
            slug="hidden-product",
            product_type="CLOTHING",
            price=10000,
            is_active=False,
        )

        self.list_url = reverse("product-list") # Assuming ViewSet router

    def test_inactive_products_hidden_from_public(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Only active product should be in the results
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["name"], "Test Product")

    def test_product_detail_retrieval(self):
        url = reverse("product-detail", kwargs={"slug": "test-product"})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Test Product")

    def test_filtering_by_category(self):
        response = self.client.get(f"{self.list_url}?category=test-category")
        self.assertEqual(len(response.data["results"]), 1)

    def test_search_and_ordering(self):
        response = self.client.get(f"{self.list_url}?search=Test")
        self.assertEqual(len(response.data["results"]), 1)