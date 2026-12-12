from django.contrib import admin

from apps.editorial.models import (
    EditorialCategory,
    EditorialPost,
    FrequentlyAskedQuestion,
)


@admin.register(EditorialCategory)
class EditorialCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(EditorialPost)
class EditorialPostAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "category",
        "status",
        "is_featured",
        "published_at",
    ]

    list_filter = [
        "status",
        "category",
        "is_featured",
    ]

    search_fields = ["title", "excerpt", "content"]

    prepopulated_fields = {"slug": ("title",)}

    readonly_fields = ["created_at", "updated_at"]


@admin.register(FrequentlyAskedQuestion)
class FAQAdmin(admin.ModelAdmin):
    list_display = [
        "question",
        "group",
        "display_order",
        "is_active",
    ]

    list_filter = ["group", "is_active"]

    search_fields = ["question", "answer"]