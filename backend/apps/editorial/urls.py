from django.urls import path, include

from apps.editorial.views import (
    EditorialCategoryListView,
    EditorialPostListView,
    EditorialPostDetailView,
    FAQListView,
)

urlpatterns = [
    path(
        "categories/",
        EditorialCategoryListView.as_view(),
        name="editorial-categories",
    ),
    path(
        "posts/",
        EditorialPostListView.as_view(),
        name="editorial-posts",
    ),
    path(
        "posts/<slug:slug>/",
        EditorialPostDetailView.as_view(),
        name="editorial-post-detail",
    ),
    path(
        "faqs/",
        FAQListView.as_view(),
        name="editorial-faqs",
    ),
    path(
    "api/admin/editorial/",
     include("apps.editorial.admin_urls"),
),
]