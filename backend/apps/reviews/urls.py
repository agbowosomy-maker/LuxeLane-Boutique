from django.urls import path

from apps.reviews.views import (
    ProductReviewListView,
    CreateProductReviewView,
    AdminReviewModerationView,
)

urlpatterns = [
    path(
        "products/<int:product_id>/",
        ProductReviewListView.as_view(),
        name="product-review-list"
    ),
    path(
        "create/",
        CreateProductReviewView.as_view(),
        name="create-product-review"
    ),
    path(
        "admin/<int:review_id>/moderate/",
        AdminReviewModerationView.as_view(),
        name="moderate-review"
    ),
]