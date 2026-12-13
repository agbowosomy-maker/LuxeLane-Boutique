from rest_framework import serializers

from apps.reviews.models import ProductReview, ReviewImage
from apps.orders.models import Order, OrderItem
from apps.core.validators import validate_image_upload


class ReviewImageSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(
        validators=[validate_image_upload]  # APPLIED VALIDATOR
    )

    class Meta:
        model = ReviewImage
        fields = ["id", "image", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProductReviewSerializer(serializers.ModelSerializer):
    images = ReviewImageSerializer(many=True, read_only=True)
    customer_name = serializers.SerializerMethodField()
    verified_purchase = serializers.SerializerMethodField()

    class Meta:
        model = ProductReview
        fields = [
            "id",
            "customer_name",
            "rating",
            "title",
            "comment",
            "fit_tag",
            "shade_tag",
            "verified_purchase",
            "images",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "customer_name",
            "verified_purchase",
            "images",
            "created_at",
        ]

    def get_customer_name(self, obj):
        first_name = (
            obj.user.first_name.strip()
            if obj.user.first_name
            else ""
        )
        return first_name or "Verified customer"

    def get_verified_purchase(self, obj):
        return obj.order_id is not None


class CreateProductReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = [
            "product",
            "order",
            "rating",
            "title",
            "comment",
            "fit_tag",
            "shade_tag",
        ]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Rating must be between 1 and 5."
            )
        return value

    def validate(self, attrs):
        request = self.context["request"]
        user = request.user

        product = attrs.get("product")
        order = attrs.get("order")

        if order is None:
            raise serializers.ValidationError({
                "order": "An order is required to submit a review."
            })

        if order.user_id != user.id:
            raise serializers.ValidationError({
                "order": "This order does not belong to you."
            })

        if order.payment_status != Order.PaymentStatus.PAID:
            raise serializers.ValidationError({
                "order": "You can only review items from paid orders."
            })

        if not OrderItem.objects.filter(
            order=order,
            product=product,
        ).exists():
            raise serializers.ValidationError({
                "product": "This product is not in the selected order."
            })

        if ProductReview.objects.filter(
            user=user,
            product=product,
        ).exists():
            raise serializers.ValidationError({
                "detail": "You have already reviewed this product."
            })

        return attrs

    def create(self, validated_data):
        validated_data["status"] = (
            ProductReview.ModerationStatus.PENDING
        )
        return super().create(validated_data)


class ReviewModerateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = ["status"]

    def validate_status(self, value):
        allowed_statuses = [
            ProductReview.ModerationStatus.APPROVED,
            ProductReview.ModerationStatus.REJECTED,
        ]

        if value not in allowed_statuses:
            raise serializers.ValidationError(
                "A review can only be approved or rejected."
            )

        return value