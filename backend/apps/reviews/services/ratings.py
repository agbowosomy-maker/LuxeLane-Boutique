from django.db.models import Avg, Count
from apps.reviews.models import ProductReview


def get_product_rating_summary(product):
    """
    Calculates the rating summary for a single product.
    Used primarily by the ProductDetailSerializer.
    """
    reviews = ProductReview.objects.filter(
        product=product,
        status=ProductReview.ModerationStatus.APPROVED
    )

    summary = reviews.aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id")
    )

    distribution = {
        rating: reviews.filter(rating=rating).count()
        for rating in range(1, 6)
    }

    return {
        "average_rating": round(summary["average_rating"] or 0, 1),
        "total_reviews": summary["total_reviews"],
        "distribution": distribution,
    }