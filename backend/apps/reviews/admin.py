from django.contrib import admin

from apps.reviews.models import ProductReview, ReviewImage


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "user",
        "rating",
        "verified_purchase",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "rating",
        "created_at",
    )

    search_fields = (
        "product__name",
        "user__email",
        "title",
        "comment",
    )

    readonly_fields = (
        "user",
        "product",
        "order",
        "verified_purchase",
        "created_at",
        "updated_at",
    )

    inlines = [ReviewImageInline]

    actions = ["approve_reviews", "reject_reviews"]

    @admin.display(boolean=True, description="Verified purchase")
    def verified_purchase(self, obj):
        return bool(obj.order_id)

    @admin.action(description="Approve selected reviews")
    def approve_reviews(self, request, queryset):
        queryset.update(status=ProductReview.ModerationStatus.APPROVED)

    @admin.action(description="Reject selected reviews")
    def reject_reviews(self, request, queryset):
        queryset.update(status=ProductReview.ModerationStatus.REJECTED)