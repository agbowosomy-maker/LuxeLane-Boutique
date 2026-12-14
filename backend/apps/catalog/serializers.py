from django.utils.text import slugify
from rest_framework import serializers

from .models import (
    Brand, Category, Product, ProductImage, ProductVariant, BackInStockAlert,
)
from apps.reviews.services.ratings import get_product_rating_summary
from apps.core.validators import validate_image_upload


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = [
            "id", "name", "slug", "description", "logo_url",
            "website", "origin", "is_featured", "is_active",
        ]


class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source="parent.name", read_only=True)
    image = serializers.ImageField(
        required=False,
        allow_null=True,
        validators=[validate_image_upload]
    )

    class Meta:
        model = Category
        fields = [
            "id", "name", "slug", "description", "image", "parent",
            "parent_name", "is_active",
        ]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        if instance.image:
            request = self.context.get("request")
            if request:
                representation["image"] = request.build_absolute_uri(instance.image.url)
            else:
                representation["image"] = instance.image.url
        return representation


class ProductImageSerializer(serializers.ModelSerializer):
    # Use ImageField for uploads, and keep image_url as a read-only fallback
    image = serializers.ImageField(
        required=False,
        validators=[validate_image_upload]  # APPLIED VALIDATOR
    )
    image_url = serializers.URLField(required=False, allow_blank=True)

    class Meta:
        model = ProductImage
        fields = [
            "id", "product", "image", "image_url", "alt_text",
            "is_primary", "sort_order", "variant",
        ]
        read_only_fields = ["id"]

    def to_representation(self, instance):
        """Ensure the API returns the full URL for uploaded images."""
        representation = super().to_representation(instance)
        if instance.image:
            request = self.context.get("request")
            if request:
                representation["image"] = request.build_absolute_uri(instance.image.url)
            else:
                representation["image"] = instance.image.url
        return representation

    def validate(self, attrs):
        if not self.instance and not attrs.get("image") and not attrs.get("image_url"):
            raise serializers.ValidationError("Either 'image' (file) or 'image_url' must be provided.")
        return attrs

    def create(self, validated_data):
        product = validated_data["product"]
        is_primary = validated_data.get("is_primary", False)
        if is_primary:
            ProductImage.objects.filter(product=product, is_primary=True).update(is_primary=False)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        is_primary = validated_data.get("is_primary", instance.is_primary)
        if is_primary:
            ProductImage.objects.filter(product=instance.product, is_primary=True).exclude(pk=instance.pk).update(is_primary=False)
        return super().update(instance, validated_data)


class ProductVariantSerializer(serializers.ModelSerializer):
    stock = serializers.IntegerField(source="stock_quantity", read_only=True)
    available = serializers.SerializerMethodField()

    class Meta:
        model = ProductVariant
        fields = [
            "id", "sku", "variant_type", "size", "colour", "shade",
            "color_or_shade_name", "hex_code", "undertone", "stock",
            "stock_quantity", "price_override", "available", "is_active",
        ]

    def get_available(self, obj):
        return obj.is_active and obj.stock_quantity > 0


class ProductListSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    average_rating = serializers.FloatField(read_only=True)
    total_reviews = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "brand", "category", "product_type",
            "price", "compare_at_price", "is_new_arrival", "is_trending",
            "is_featured", "primary_image", "created_at",
            "average_rating", "total_reviews",
        ]

    def get_primary_image(self, obj):
        images = list(obj.images.all())
        image = next((item for item in images if item.is_primary), None)
        if image is None and images:
            image = images[0]
        if image is None:
            return None
        return ProductImageSerializer(image, context=self.context).data


class ProductDetailSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    rating_summary = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()

    brand_id = serializers.PrimaryKeyRelatedField(
        queryset=Brand.objects.all(), source="brand", write_only=True, required=False
    )
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", write_only=True, required=False
    )

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "brand", "brand_id", "category", "category_id",
            "description", "model_fit_note", "care_or_ingredients", "occasion_tag",
            "product_type", "sku", "price", "compare_at_price", "external_source",
            "external_id", "is_active", "is_new_arrival", "is_trending", "is_featured",
            "images", "variants", "created_at", "updated_at",
            "rating_summary", "reviews",
        ]
        read_only_fields = ["id", "external_source", "external_id", "created_at", "updated_at"]
        extra_kwargs = {"slug": {"required": False}}

    def get_rating_summary(self, obj):
        return get_product_rating_summary(obj)

    def get_reviews(self, obj):
        from apps.reviews.models import ProductReview
        approved_reviews = ProductReview.objects.filter(
            product=obj,
            status=ProductReview.ModerationStatus.APPROVED
        ).select_related("user").order_by("-created_at")
        return [
            {
                "id": review.id, "rating": review.rating, "title": review.title,
                "comment": review.comment, "user_name": review.user.first_name or "Anonymous",
                "is_verified_purchase": review.order is not None, "created_at": review.created_at,
            }
            for review in approved_reviews
        ]

    def create(self, validated_data):
        if not validated_data.get("slug"):
            base_slug = slugify(validated_data["name"])
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            validated_data["slug"] = slug
        return super().create(validated_data)


class BackInStockAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = BackInStockAlert
        fields = ["id", "product", "variant", "email", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        product = attrs["product"]
        variant = attrs.get("variant")
        if not product.is_active:
            raise serializers.ValidationError("This product is currently unavailable.")
        if variant and variant.product_id != product.id:
            raise serializers.ValidationError("The selected variant does not belong to this product.")
        if variant and variant.stock_quantity > 0:
            raise serializers.ValidationError("This variant is already in stock.")
        return attrs