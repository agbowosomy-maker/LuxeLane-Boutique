from django.shortcuts import get_object_or_404
from django.conf import settings
from django.utils import timezone
from django.core.cache import cache

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import MultiPartParser, FormParser

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.catalog.models import ProductVariant, Product

from .services import (
    get_inventory_summary,
    get_low_stock_variants,
    update_variant_stock,
)

from .serializers import (
    InventoryVariantSerializer,
    StockUpdateSerializer,
    ProductCSVUploadSerializer,
)

from .csv_import import validate_product_csv, execute_product_csv_import


class AdminInventorySummaryView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]
    def get(self, request):
        return Response(get_inventory_summary())


class AdminLowStockView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]
    def get(self, request):
        variants = get_low_stock_variants()
        serializer = InventoryVariantSerializer(variants, many=True)
        return Response(serializer.data)


class AdminStockUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def patch(self, request, variant_id):
        serializer = StockUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        variant = get_object_or_404(ProductVariant, pk=variant_id)

        try:
            result = update_variant_stock(
                variant.id,
                serializer.validated_data["stock_quantity"],
                request.user,
            )
        except ProductVariant.DoesNotExist:
            raise ValidationError("Product variant could not be found.")
        except ValueError as error:
            raise ValidationError(str(error))

        return Response({
            "message": "Inventory updated successfully.",
            "previous_quantity": result["previous_quantity"],
            "stock_quantity": result["new_quantity"],
        })


class AdminProductCSVPreviewView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = ProductCSVUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data["file"]

        try:
            result = validate_product_csv(uploaded_file)
        except ValueError as error:
            raise ValidationError(str(error))

        return Response({
            "message": "CSV validation completed.",
            "valid_count": result["valid_count"],
            "invalid_count": result["invalid_count"],
            "errors": result["errors"],
        })


# --- NEW VIEW: CSV IMPORT EXECUTION ---
class AdminProductCSVImportView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = ProductCSVUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data["file"]

        try:
            result = execute_product_csv_import(uploaded_file)
        except ValueError as error:
            raise ValidationError(str(error))

        return Response({
            "message": "CSV import completed.",
            "imported_count": result["imported_count"],
            "failed_count": result["failed_count"],
            "errors": result["errors"],
        })


class AdminCatalogueSourcesView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]
    def get(self, request):
        sources = [
            {"name": "Shopify", "configured": bool(getattr(settings, "SHOPIFY_STORE_DOMAINS", []))},
            {"name": "ASOS", "configured": bool(getattr(settings, "ASOS_API_ENDPOINT", ""))},
            {"name": "Beauty catalogue", "configured": bool(getattr(settings, "BEAUTY_CATALOGUE_API_KEY", ""))},
        ]
        return Response({"sources": sources})


class AdminCatalogueConfigView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]
    def get(self, request):
        markup = getattr(settings, "CATALOG_MARKUP_PERCENT", 20)
        exchange_url = getattr(settings, "EXCHANGE_RATE_API_URL", "")
        
        last_exchange_rate = cache.get("last_exchange_rate", None)
        last_exchange_updated = cache.get("last_exchange_rate_updated_at", None)
        last_product = Product.objects.order_by("-created_at").first()
        
        return Response({
            "catalog_markup_percent": markup,
            "exchange_rate_endpoint_configured": bool(exchange_url),
            "last_known_exchange_rate": last_exchange_rate,
            "last_exchange_rate_updated_at": last_exchange_updated,
            "last_catalogue_import_at": last_product.created_at if last_product else None,
        })