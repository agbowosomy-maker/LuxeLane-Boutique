
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
)

from .serializers import (
    BrandSerializer,
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ProductImageSerializer,
    ProductVariantSerializer,
)

from .filters import ProductFilter
from .permissions import IsAdminOrReadOnly


class BrandViewSet(viewsets.ModelViewSet):

    queryset = Brand.objects.all().order_by("name")

    serializer_class = BrandSerializer

    permission_classes = [IsAdminOrReadOnly]

    lookup_field = "slug"

    def get_queryset(self):

        queryset = super().get_queryset()

        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            queryset = queryset.filter(is_active=True)

        return queryset


class CategoryViewSet(viewsets.ModelViewSet):

    queryset = Category.objects.select_related(
        "parent"
    ).all()

    serializer_class = CategorySerializer

    permission_classes = [IsAdminOrReadOnly]

    lookup_field = "slug"

    def get_queryset(self):

        queryset = super().get_queryset()

        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            queryset = queryset.filter(is_active=True)

        return queryset


class ProductViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAdminOrReadOnly]

    lookup_field = "slug"

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_class = ProductFilter

    search_fields = [
        "name",
        "brand__name",
        "category__name",
        "description",
        "occasion_tag",
    ]

    ordering_fields = [
        "price",
        "created_at",
        "name",
    ]

    ordering = ["-created_at"]

    def get_queryset(self):

        queryset = Product.objects.select_related(
            "brand",
            "category",
        ).prefetch_related(
            "images",
            "variants",
        )

        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            queryset = queryset.filter(
                is_active=True,
                brand__is_active=True,
                category__is_active=True,
            )

        return queryset

    def get_serializer_class(self):

        if self.action == "list":
            return ProductListSerializer

        return ProductDetailSerializer


class ProductImageViewSet(viewsets.ModelViewSet):

    queryset = ProductImage.objects.select_related(
        "product",
        "variant",
    ).all()

    serializer_class = ProductImageSerializer

    permission_classes = [IsAdminOrReadOnly]


class ProductVariantViewSet(viewsets.ModelViewSet):

    queryset = ProductVariant.objects.select_related(
        "product",
    ).all()

    serializer_class = ProductVariantSerializer

    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):

        queryset = super().get_queryset()

        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            queryset = queryset.filter(
                is_active=True,
                product__is_active=True,
                product__brand__is_active=True,
                product__category__is_active=True,
            )

        return queryset
