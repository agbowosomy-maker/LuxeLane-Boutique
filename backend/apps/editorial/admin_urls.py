from django.urls import path

from apps.editorial.admin_views import (
    AdminEditorialCategoryListCreateView,
    AdminEditorialPostDetailView,
    AdminEditorialPostListCreateView,
    AdminFAQDetailView,
    AdminFAQListCreateView,
)

urlpatterns = [
    path(
        "posts/",
        AdminEditorialPostListCreateView.as_view(),
        name="admin-editorial-post-create",
    ),
    path(
        "posts/<int:pk>/",
        AdminEditorialPostDetailView.as_view(),
        name="admin-editorial-post-detail",
    ),
    path(
        "categories/",
        AdminEditorialCategoryListCreateView.as_view(),
        name="admin-editorial-category-list-create",
    ),
    path(
        "faqs/",
        AdminFAQListCreateView.as_view(),
        name="admin-editorial-faq-list-create",
    ),
    path(
        "faqs/<int:pk>/",
        AdminFAQDetailView.as_view(),
        name="admin-editorial-faq-detail",
    ),
]