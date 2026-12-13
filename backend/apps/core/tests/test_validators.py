from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import Image

from apps.core.validators import validate_image_upload


class ImageValidatorTests(SimpleTestCase):

    def create_image(self, image_format="PNG"):
        buffer = BytesIO()

        Image.new(
            "RGB",
            (100, 100),
            color="white",
        ).save(buffer, format=image_format)

        buffer.seek(0)

        extension = image_format.lower()

        return SimpleUploadedFile(
            f"test.{extension}",
            buffer.read(),
            content_type=f"image/{extension}",
        )

    def test_accepts_valid_png(self):
        image = self.create_image("PNG")

        validate_image_upload(image)

    def test_accepts_valid_jpeg(self):
        image = self.create_image("JPEG")

        validate_image_upload(image)

    def test_accepts_valid_webp(self):
        image = self.create_image("WEBP")

        validate_image_upload(image)

    def test_rejects_invalid_file_content(self):
        upload = SimpleUploadedFile(
            "fake.png",
            b"This is not an image",
            content_type="image/png",
        )

        with self.assertRaises(ValidationError):
            validate_image_upload(upload)

    def test_rejects_unsupported_extension(self):
        upload = SimpleUploadedFile(
            "document.pdf",
            b"Not an image",
            content_type="application/pdf",
        )

        with self.assertRaises(ValidationError):
            validate_image_upload(upload)

    def test_rejects_oversized_file(self):
        upload = SimpleUploadedFile(
            "large.png",
            b"x" * (5 * 1024 * 1024 + 1),
            content_type="image/png",
        )

        with self.assertRaises(ValidationError):
            validate_image_upload(upload)