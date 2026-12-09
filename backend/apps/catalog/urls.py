from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    BrandViewSet,
    CategoryViewSet,
    ProductViewSet,
    ProductImageViewSet,
    ProductVariantViewSet,
    BackInStockAlertCreateView,
)


router = DefaultRouter()

router.register(
    "brands",
    BrandViewSet,
    basename="brand"
)

router.register(
    "categories",
    CategoryViewSet,
    basename="category"
)

router.register(
    "products",
    ProductViewSet,
    basename="product"
)

router.register(
    "images",
    ProductImageViewSet,
    basename="product-image"
)

router.register(
    "variants",
    ProductVariantViewSet,
    basename="product-variant"
)


urlpatterns = [
    path(
        "back-in-stock/",
        BackInStockAlertCreateView.as_view(),
        name="back-in-stock-alert",
    ),
    path("", include(router.urls)),
]