from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.reviews.models import ProductReview
from apps.catalog.models import Product, Brand, Category

User = get_user_model()

class ModerationAPITests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(email="cust@example.com", password="pwd")
        self.admin = User.objects.create_superuser(email="admin@example.com", password="pwd")
        
        self.brand = Brand.objects.create(name="B", slug="b")
        self.category = Category.objects.create(name="C", slug="c")
        self.product = Product.objects.create(name="P", slug="p", price=100, brand=self.brand, category=self.category)
        
        self.review = ProductReview.objects.create(
            user=self.customer, product=self.product,
            rating=1, title="Terrible", comment="...",
            status=ProductReview.ModerationStatus.PENDING
        )

    def test_only_administrators_can_moderate_reviews(self):
        # Mock admin URL
        moderate_url = f"/api/reviews/{self.review.id}/moderate/" 
        
        self.client.force_authenticate(user=self.customer)
        response = self.client.patch(moderate_url, {"status": "APPROVED"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_approve_review(self):
        moderate_url = f"/api/reviews/{self.review.id}/moderate/"
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(moderate_url, {"status": "APPROVED"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.review.refresh_from_db()
        self.assertEqual(self.review.status, ProductReview.ModerationStatus.APPROVED)