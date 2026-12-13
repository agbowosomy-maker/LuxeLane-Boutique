
import os
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from PIL import Image

from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Brand, Category, Product

User = get_user_model()


class ProductImageUploadSecurityTests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="image-admin@example.com",
            password="SecurePass123!",
        )

        brand = Brand.objects.create(
            name="Upload Test Brand",
            slug="upload-test-brand",
        )

        category = Category.objects.create(
            name="Upload Test Category",
            slug="upload-test-category",
        )

        self.product = Product.objects.create(
            brand=brand,
            category=category,
            name="Upload Test Product",
            slug="upload-test-product",
            product_type=Product.ProductType.CLOTHING,
            price=1000,
        )

        self.url = reverse("product-image-list")

        self.client.force_authenticate(user=self.admin)

    def test_invalid_image_upload_returns_400(self):
        invalid_image = SimpleUploadedFile(
            "not-an-image.png",
            b"This is not image data.",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "product": self.product.pk,
                "image": invalid_image,
            },
            format="multipart",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_oversized_image_upload_returns_400(self):
        # Generate a valid PNG larger than the configured 5 MB limit.
        width = height = 1400

        pixels = os.urandom(width * height * 3)

        image = Image.frombytes(
            "RGB",
            (width, height),
            pixels,
        )

        buffer = BytesIO()

        image.save(
            buffer,
            format="PNG",
            compress_level=0,
        )

        image_bytes = buffer.getvalue()

        self.assertGreater(
            len(image_bytes),
            5 * 1024 * 1024,
        )

        oversized_image = SimpleUploadedFile(
            "oversized.png",
            image_bytes,
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "product": self.product.pk,
                "image": oversized_image,
            },
            format="multipart",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
