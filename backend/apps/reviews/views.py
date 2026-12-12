from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser

from apps.orders.permissions import IsLuxeLaneAdmin
from .models import ProductReview, ReviewImage
from .serializers import (
    ProductReviewSerializer,
    CreateProductReviewSerializer,
    ReviewImageSerializer,
    ReviewModerateSerializer,
)


class ProductReviewListView(generics.ListAPIView):
    """
    Public endpoint to list all APPROVED reviews for a specific product.
    """
    serializer_class = ProductReviewSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        product_id = self.kwargs.get("product_id")
        return ProductReview.objects.filter(
            product_id=product_id,
            status=ProductReview.ModerationStatus.APPROVED
        ).select_related("user").prefetch_related("images").order_by("-created_at")


class CreateProductReviewView(generics.CreateAPIView):
    """
    Endpoint for a customer to submit a review.
    """
    serializer_class = CreateProductReviewSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # The serializer validates that the user bought the product
        # and forces the status to PENDING
        serializer.save(user=self.request.user)


class AdminReviewModerationView(APIView):
    """
    Endpoint for admins to approve or reject a review.
    """
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def patch(self, request, review_id):
        try:
            review = ProductReview.objects.get(pk=review_id)
        except ProductReview.DoesNotExist:
            return Response({"detail": "Review not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ReviewModerateSerializer(review, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": f"Review status updated to {review.status}."},
            status=status.HTTP_200_OK,
        )


class ReviewImageUploadView(APIView):
    """
    Endpoint to upload images to an existing review.
    (You didn't include this in your urls.py, but you can add it if you need it)
    """
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, review_id):
        try:
            review = ProductReview.objects.get(id=review_id, user=request.user)
        except ProductReview.DoesNotExist:
            return Response({"detail": "Review not found."}, status=status.HTTP_404_NOT_FOUND)

        image = request.FILES.get("image")
        if not image:
            return Response({"detail": "No image provided."}, status=status.HTTP_400_BAD_REQUEST)

        review_image = ReviewImage.objects.create(review=review, image=image)
        serializer = ReviewImageSerializer(review_image)
        return Response(serializer.data, status=status.HTTP_201_CREATED)