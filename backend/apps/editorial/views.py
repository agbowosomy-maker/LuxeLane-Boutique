from django.utils import timezone
from django.utils.text import slugify

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError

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


# --- PUBLIC VIEWS ---

class EditorialCategoryListView(generics.ListAPIView):
    serializer_class = EditorialCategorySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return EditorialCategory.objects.filter(is_active=True)


class EditorialPostListView(generics.ListAPIView):
    serializer_class = EditorialPostSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = (
            EditorialPost.objects
            .filter(
                status=EditorialPost.Status.PUBLISHED,
                published_at__lte=timezone.now(),
            )
            .select_related("category", "author")
        )
        category = self.request.query_params.get("category")
        featured = self.request.query_params.get("featured")
        if category:
            queryset = queryset.filter(category__slug=category)
        if featured == "true":
            queryset = queryset.filter(is_featured=True)
        return queryset


class EditorialPostDetailView(generics.RetrieveAPIView):
    serializer_class = EditorialPostSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return (
            EditorialPost.objects
            .filter(
                status=EditorialPost.Status.PUBLISHED,
                published_at__lte=timezone.now(),
            )
            .select_related("category", "author")
        )


class FAQListView(generics.ListAPIView):
    serializer_class = FAQSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = FrequentlyAskedQuestion.objects.filter(is_active=True)
        group = self.request.query_params.get("group")
        if group:
            queryset = queryset.filter(group=group)
        return queryset


# --- ADMIN VIEWS ---

class AdminEditorialPostCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsLuxeLaneAdmin]

    def post(self, request):
        serializer = EditorialPostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Generate a unique slug if not provided
        title = serializer.validated_data.get("title")
        base_slug = slugify(title)
        slug = base_slug
        counter = 1
        while EditorialPost.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        # Ensure author is set
        post = serializer.save(author=request.user, slug=slug)
        
        return Response(
            EditorialPostSerializer(post).data,
            status=status.HTTP_201_CREATED,
        )


class AdminFAQCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsLuxeLaneAdmin]

    def post(self, request):
        serializer = FAQSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        faq = serializer.save()
        return Response(FAQSerializer(faq).data, status=status.HTTP_201_CREATED)