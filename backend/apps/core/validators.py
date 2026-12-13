from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_IMAGE_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP",
}


def validate_image_upload(upload):
    """
    Validate an uploaded image's size, format and actual image content.
    """

    if upload.size > MAX_IMAGE_SIZE:
        raise ValidationError(
            "Image size cannot exceed 5 MB."
        )

    extension = Path(upload.name).suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValidationError(
            "Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    try:
        upload.seek(0)

        with Image.open(upload) as image:
            image.verify()

            if image.format not in ALLOWED_IMAGE_FORMATS:
                raise ValidationError(
                    "Unsupported image format."
                )

        upload.seek(0)

    except (UnidentifiedImageError, OSError):
        raise ValidationError(
            "The uploaded file is not a valid image."
        )
    finally:
        upload.seek(0)