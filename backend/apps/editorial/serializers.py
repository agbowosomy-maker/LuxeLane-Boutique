from rest_framework import serializers

from apps.editorial.models import (
    EditorialCategory,
    EditorialPost,
    FrequentlyAskedQuestion,
)


class EditorialCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = EditorialCategory
        fields = ["id", "name", "slug", "description"]


class EditorialPostSerializer(serializers.ModelSerializer):

    category_details = EditorialCategorySerializer(
        source="category",
        read_only=True,
    )

    author_name = serializers.CharField(
        source="author.get_full_name",
        read_only=True,
    )

    class Meta:
        model = EditorialPost
        fields = [
            "id",
            "title",
            "slug",
            "excerpt",
            "content",
            "cover_image",
            "read_time_minutes",
            "status",
            "is_featured",
            "published_at",
            "category",
            "category_details",
            "author_name",
        ]
        read_only_fields = ["slug"]


class FAQSerializer(serializers.ModelSerializer):

    class Meta:
        model = FrequentlyAskedQuestion
        fields = [
            "id",
            "question",
            "answer",
            "group",
            "display_order",
        ]