from rest_framework import serializers

from apps.catalog.models import Product, ProductVariant
from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )
    product_slug = serializers.CharField(
        source="product.slug",
        read_only=True,
    )
    product_price = serializers.DecimalField(
        source="product.price",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    product_image = serializers.SerializerMethodField()
    variant_label = serializers.SerializerMethodField()
    available_stock = serializers.SerializerMethodField()
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "product_name",
            "product_slug",
            "product_price",
            "product_image",
            "variant",
            "variant_label",
            "quantity",
            "available_stock",
            "saved_for_later",
            "line_total",
            "added_at",
        ]
        read_only_fields = [
            "id",
            "product_name",
            "product_slug",
            "product_price",
            "product_image",
            "variant_label",
            "available_stock",
            "line_total",
            "added_at",
        ]

    def get_product_image(self, obj):
        image = obj.product.images.filter(is_primary=True).first()

        if image and image.image:
            return image.image.url

        return None

    def get_variant_label(self, obj):
        if not obj.variant:
            return None

        parts = [
            obj.variant.size,
            obj.variant.color_or_shade_name,
        ]

        return " / ".join(part for part in parts if part)

    def get_available_stock(self, obj):
        if obj.variant:
            return obj.variant.stock_quantity

        return getattr(obj.product, "stock_quantity", 0)

    def get_line_total(self, obj):
        price = obj.variant.price_override or obj.product.price \
            if obj.variant else obj.product.price

        return price * obj.quantity


class AddCartItemSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True)
    )

    variant = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.all(),
        required=False,
        allow_null=True,
    )

    quantity = serializers.IntegerField(
        min_value=1,
        max_value=20,
        default=1,
    )

    def validate(self, attrs):
        product = attrs["product"]
        variant = attrs.get("variant")
        quantity = attrs["quantity"]

        if variant and variant.product_id != product.id:
            raise serializers.ValidationError({
                "variant": "This variant does not belong to this product."
            })

        if variant:
            available = variant.stock_quantity
        else:
            available = getattr(product, "stock_quantity", 0)

        if quantity > available:
            raise serializers.ValidationError({
                "quantity": f"Only {available} unit(s) are currently available."
            })

        return attrs


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(
        min_value=1,
        max_value=20,
    )


# ---------------------------------------------------------
# NEW: ABANDONED CART RECOVERY SERIALIZER
# ---------------------------------------------------------

class CartRecoveryConsentSerializer(serializers.Serializer):
    email = serializers.EmailField()
    consent = serializers.BooleanField()

    def validate_email(self, value):
        return value.strip().lower()