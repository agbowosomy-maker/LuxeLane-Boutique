from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalog.models import Brand, Category, Product, ProductVariant
from apps.cart.models import Cart, CartItem


User = get_user_model()


class CartAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            email="cart@example.com",
            password="TestPassword123!",
        )

        self.brand = Brand.objects.create(
            name="Test Brand",
            slug="test-brand",
            is_active=True,
        )

        self.category = Category.objects.create(
            name="Test Category",
            slug="test-category",
            is_active=True,
        )

        self.product = Product.objects.create(
            name="Test Trainer",
            slug="test-trainer",
            brand=self.brand,
            category=self.category,
            price="50000.00",
            is_active=True,
        )

        self.variant = ProductVariant.objects.create(
            product=self.product,
            sku="TEST-TRAINER-40",
            size="40",
            stock_quantity=5,
        )

    def test_guest_can_add_item(self):
        response = self.client.post(
            "/api/cart/items/",
            {
                "product": self.product.id,
                "variant": self.variant.id,
                "quantity": 2,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data["cart"]["item_count"],
            2,
        )

    def test_guest_cart_token_is_returned(self):
        response = self.client.post(
            "/api/cart/items/",
            {
                "product": self.product.id,
                "variant": self.variant.id,
                "quantity": 1,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            response.data["cart"]["guest_token"]
        )

    def test_guest_can_retrieve_existing_cart(self):
        cart = Cart.objects.create()
        CartItem.objects.create(
            cart=cart,
            product=self.product,
            variant=self.variant,
            quantity=2,
        )

        response = self.client.get(
            "/api/cart/",
            HTTP_X_CART_TOKEN=str(cart.guest_token),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["item_count"], 2)

    def test_cannot_add_more_than_available_stock(self):
        response = self.client.post(
            "/api/cart/items/",
            {
                "product": self.product.id,
                "variant": self.variant.id,
                "quantity": 10,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_variant_must_belong_to_product(self):
        other_product = Product.objects.create(
            name="Other Trainer",
            slug="other-trainer",
            brand=self.brand,
            category=self.category,
            price="60000.00",
            is_active=True,
        )

        response = self.client.post(
            "/api/cart/items/",
            {
                "product": other_product.id,
                "variant": self.variant.id,
                "quantity": 1,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_adding_same_variant_increments_quantity(self):
        cart = Cart.objects.create()

        self.client.post(
            "/api/cart/items/",
            {
                "product": self.product.id,
                "variant": self.variant.id,
                "quantity": 1,
            },
            format="json",
            HTTP_X_CART_TOKEN=str(cart.guest_token),
        )

        self.client.post(
            "/api/cart/items/",
            {
                "product": self.product.id,
                "variant": self.variant.id,
                "quantity": 2,
            },
            format="json",
            HTTP_X_CART_TOKEN=str(cart.guest_token),
        )

        item = CartItem.objects.get(cart=cart)

        self.assertEqual(item.quantity, 3)

    def test_authenticated_user_has_separate_cart(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/cart/")

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            Cart.objects.filter(user=self.user).exists()
        )

    def test_cart_total_uses_database_price(self):
        cart = Cart.objects.create()

        CartItem.objects.create(
            cart=cart,
            product=self.product,
            variant=self.variant,
            quantity=2,
        )

        response = self.client.get(
            "/api/cart/",
            HTTP_X_CART_TOKEN=str(cart.guest_token),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["subtotal"], "100000.00")

    def test_save_for_later_removes_item_from_active_count(self):
        cart = Cart.objects.create()

        item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            variant=self.variant,
            quantity=1,
        )

        response = self.client.post(
            f"/api/cart/items/{item.id}/save/",
            {},
            HTTP_X_CART_TOKEN=str(cart.guest_token),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["item_count"], 0)
        self.assertEqual(len(response.data["saved_items"]), 1)

    def test_remove_cart_item(self):
        cart = Cart.objects.create()

        item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            variant=self.variant,
            quantity=1,
        )

        response = self.client.delete(
            f"/api/cart/items/{item.id}/remove/",
            HTTP_X_CART_TOKEN=str(cart.guest_token),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            CartItem.objects.filter(id=item.id).exists()
        )