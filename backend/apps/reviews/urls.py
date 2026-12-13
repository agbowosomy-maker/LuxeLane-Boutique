
from django.urls import path

from apps.reviews.views import (
    ProductReviewListView,
    CreateProductReviewView,
    AdminReviewModerationView,
    ReviewImageUploadView,
)


urlpatterns = [
    # Customer review submission
    path(
        "",
        CreateProductReviewView.as_view(),
        name="create-product-review",
    ),

    # Existing create route retained for compatibility
    path(
        "create/",
        CreateProductReviewView.as_view(),
        name="create-product-review-legacy",
    ),

    # Public approved reviews for a product
    path(
        "products/<int:product_id>/",
        ProductReviewListView.as_view(),
        name="product-review-list",
    ),

    # Admin moderation route expected by the tests
    path(
        "<int:review_id>/moderate/",
        AdminReviewModerationView.as_view(),
        name="moderate-review",
    ),

    # Existing admin route retained for compatibility
    path(
        "admin/<int:review_id>/moderate/",
        AdminReviewModerationView.as_view(),
        name="moderate-review-legacy",
    ),

    # Customer review image upload
    path(
        "<int:review_id>/images/",
        ReviewImageUploadView.as_view(),
        name="review-image-upload",
    ),
]
