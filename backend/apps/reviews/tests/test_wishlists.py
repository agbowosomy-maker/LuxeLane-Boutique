from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import WishlistItem
from apps.catalog.models import Brand, Category, Product

User = get_user_model()


def get_results(data):
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    return data


class WishlistAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="customer@example.com", password="password123")
        self.other_user = User.objects.create_user(email="other@example.com", password="password123")

        self.brand = Brand.objects.create(name="Test Brand", slug="test-brand")
        self.category = Category.objects.create(name="Test Cat", slug="test-cat")
        self.product = Product.objects.create(
            name="Test Product",
            slug="test-product",
            price=1000,
            product_type=Product.ProductType.CLOTHING,
            brand=self.brand,
            category=self.category,
            is_active=True,
        )
        self.inactive_product = Product.objects.create(
            name="Dead Product",
            slug="dead-product",
            price=1000,
            product_type=Product.ProductType.CLOTHING,
            brand=self.brand,
            category=self.category,
            is_active=False,
        )

        self.wishlist_url = reverse("wishlist")
        self.toggle_url = reverse("wishlist-toggle", kwargs={"product_id": self.product.id})

    def test_authenticated_customer_can_add_a_product(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.toggle_url)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(WishlistItem.objects.filter(user=self.user, product=self.product).exists())

    def test_adding_same_product_twice_does_not_create_duplicates(self):
        self.client.force_authenticate(user=self.user)
        self.client.post(self.toggle_url)
        # Second POST should remove it (toggle logic), leaving 0
        self.client.post(self.toggle_url)
        self.assertEqual(WishlistItem.objects.filter(user=self.user, product=self.product).count(), 0)

    def test_customer_can_remove_a_saved_product(self):
        item = WishlistItem.objects.create(user=self.user, product=self.product)
        self.client.force_authenticate(user=self.user)
        delete_url = reverse("wishlist-remove", kwargs={"item_id": item.id})
        response = self.client.delete(delete_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(WishlistItem.objects.filter(id=item.id).exists())

    def test_customer_can_only_retrieve_their_own_wishlist(self):
        WishlistItem.objects.create(user=self.user, product=self.product)
        self.client.force_authenticate(user=self.other_user)
        response = self.client.get(self.wishlist_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(get_results(response.data)), 0)  # Other user has no items

    def test_inactive_products_cannot_be_newly_added(self):
        self.client.force_authenticate(user=self.user)
        inactive_url = reverse("wishlist-toggle", kwargs={"product_id": self.inactive_product.id})
        response = self.client.post(inactive_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthenticated_requests_cannot_modify_wishlist(self):
        response = self.client.post(self.toggle_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)