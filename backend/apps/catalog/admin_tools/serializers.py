from rest_framework import serializers
from apps.catalog.models import ProductVariant


class InventorySummarySerializer(serializers.Serializer):
    total_variants = serializers.IntegerField()
    available_variants = serializers.IntegerField()
    low_stock_variants = serializers.IntegerField()
    out_of_stock_variants = serializers.IntegerField()
    threshold = serializers.IntegerField()


class InventoryVariantSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )
    product_slug = serializers.CharField(
        source="product.slug",
        read_only=True,
    )

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "product",
            "product_name",
            "product_slug",
            "variant_type",
            "size",
            "colour",
            "shade",
            "color_or_shade_name",
            "stock_quantity",
            "sku",
        ]
        read_only_fields = [
            "id",
            "product",
            "product_name",
            "product_slug",
        ]


class StockUpdateSerializer(serializers.Serializer):
    stock_quantity = serializers.IntegerField(
        min_value=0
    )


# --- NEW SERIALIZER FOR CSV IMPORT ---
class ProductCSVUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        filename = value.name.lower()

        if not filename.endswith(".csv"):
            raise serializers.ValidationError(
                "Please upload a CSV file."
            )

        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError(
                "The maximum CSV size is 5 MB."
            )

        return value