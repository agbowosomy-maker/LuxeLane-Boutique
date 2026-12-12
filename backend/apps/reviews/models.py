from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class ProductReview(models.Model):
    class ModerationStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    product = models.ForeignKey(
        "catalog.Product", on_delete=models.CASCADE, related_name="reviews"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="product_reviews"
    )
    order = models.ForeignKey(
        "orders.Order", on_delete=models.PROTECT, related_name="product_reviews", null=True, blank=True
    )
    
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=150)
    comment = models.TextField(max_length=3000)
    
    # These were in your serializer but missing from the model
    fit_tag = models.CharField(max_length=50, blank=True)
    shade_tag = models.CharField(max_length=50, blank=True)

    status = models.CharField(
        max_length=20, choices=ModerationStatus.choices, default=ModerationStatus.PENDING
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "user"], name="unique_user_product_review"
            )
        ]

    def __str__(self):
        return f"{self.user.email} - {self.product.name} ({self.rating} stars)"


class ReviewImage(models.Model):
    review = models.ForeignKey(
        ProductReview, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="reviews/%Y/%m/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review image {self.pk}"