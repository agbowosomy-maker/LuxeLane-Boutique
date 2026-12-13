from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404

from apps.orders.permissions import IsLuxeLaneAdmin
from apps.core.throttles import ReviewRateThrottle
from .models import ProductReview, ReviewImage
from .serializers import (
    ProductReviewSerializer,
    CreateProductReviewSerializer,
    ReviewImageSerializer,
    ReviewModerateSerializer,
)


class ProductReviewListView(generics.ListAPIView):
    """
    Public endpoint for approved reviews belonging to a product.
    """
    serializer_class = ProductReviewSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        product_id = self.kwargs.get("product_id")

        return (
            ProductReview.objects.filter(
                product_id=product_id,
                status=ProductReview.ModerationStatus.APPROVED,
            )
            .select_related("user")
            .prefetch_related("images")
            .order_by("-created_at")
        )


class CreateProductReviewView(generics.CreateAPIView):
    """
    Authenticated customers can review products they purchased
    in paid orders.
    """
    serializer_class = CreateProductReviewSerializer
    permission_classes = [IsAuthenticated]
    throttle_classes = [ReviewRateThrottle]  # NEW

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AdminReviewModerationView(APIView):
    """
    Administrators can approve or reject submitted reviews.
    """
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def patch(self, request, review_id):
        review = get_object_or_404(
            ProductReview,
            pk=review_id,
        )

        serializer = ReviewModerateSerializer(
            review,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                "message": (
                    f"Review status updated to {review.status}."
                ),
                "review": ProductReviewSerializer(
                    review,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class ReviewImageUploadView(APIView):
    """
    Customers can upload images to their own reviews.
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, review_id):
        review = get_object_or_404(
            ProductReview,
            pk=review_id,
            user=request.user,
        )

        image = request.FILES.get("image")

        if not image:
            return Response(
                {"detail": "No image provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        review_image = ReviewImage.objects.create(
            review=review,
            image=image,
        )

        serializer = ReviewImageSerializer(
            review_image,
            context={"request": request},
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )