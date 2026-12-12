from django.utils.text import slugify
from rest_framework import generics, permissions

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.editorial.models import (
    EditorialCategory,
    EditorialPost,
    FrequentlyAskedQuestion,
)
from apps.editorial.serializers import (
    EditorialCategorySerializer,
    EditorialPostSerializer,
    FAQSerializer,
)


class AdminEditorialPostListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = EditorialPostSerializer

    def get_queryset(self):
        return (
            EditorialPost.objects
            .select_related("category", "author")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        title = serializer.validated_data.get("title", "")
        base_slug = slugify(title)
        slug = base_slug
        counter = 1
        while EditorialPost.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        serializer.save(author=self.request.user, slug=slug)


class AdminEditorialPostDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = EditorialPostSerializer

    queryset = EditorialPost.objects.select_related(
        "category",
        "author",
    )


class AdminEditorialCategoryListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = EditorialCategorySerializer
    queryset = EditorialCategory.objects.all()


class AdminFAQListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = FAQSerializer
    queryset = FrequentlyAskedQuestion.objects.all()


class AdminFAQDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = FAQSerializer
    queryset = FrequentlyAskedQuestion.objects.all()