from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Avg, Count, Q

from .models import (
    Brand, Category, Product, ProductImage, ProductVariant, BackInStockAlert,
)
from .serializers import (
    BrandSerializer, CategorySerializer, ProductListSerializer,
    ProductDetailSerializer, ProductImageSerializer,
    ProductVariantSerializer, BackInStockAlertSerializer,
)
from .filters import ProductFilter
from .permissions import IsAdminOrReadOnly
# Import the review model to annotate
from apps.reviews.models import ProductReview


class BrandViewSet(viewsets.ModelViewSet):
    # ... (Keep existing) ...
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
    # ... (Keep existing) ...
    queryset = Category.objects.select_related("parent").all()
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
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ["name", "brand__name", "category__name", "description", "occasion_tag"]
    ordering_fields = ["price", "created_at", "name"]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = Product.objects.select_related("brand", "category").prefetch_related(
            "images", "variants"
        )

        # OPTIMIZATION: Annotate average rating and review count
        # We filter the annotations so only APPROVED reviews count
        review_filter = Q(reviews__status=ProductReview.ModerationStatus.APPROVED)
        
        queryset = queryset.annotate(
            average_rating=Avg("reviews__rating", filter=review_filter),
            total_reviews=Count("reviews", filter=review_filter)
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
    # ... (Keep existing) ...
    queryset = ProductImage.objects.select_related("product", "variant").all()
    serializer_class = ProductImageSerializer
    permission_classes = [IsAdminOrReadOnly]


class ProductVariantViewSet(viewsets.ModelViewSet):
    # ... (Keep existing) ...
    queryset = ProductVariant.objects.select_related("product").all()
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


class BackInStockAlertCreateView(APIView):
    # ... (Keep existing BackInStockAlertCreateView) ...
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = BackInStockAlertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data["product"]
        variant = serializer.validated_data.get("variant")
        email = serializer.validated_data["email"]

        existing_alert = BackInStockAlert.objects.filter(
            product=product, variant=variant, email__iexact=email, is_notified=False,
        ).first()

        if existing_alert:
            return Response(
                {"message": "You already have an active alert for this product."},
                status=status.HTTP_200_OK,
            )

        serializer.save()
        return Response(
            {"message": "Alert created successfully.", "data": serializer.data},
            status=status.HTTP_201_CREATED,
        )