from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "api/",
        include("apps.core.urls"),
    ),

    path(
        "api/auth/",
        include("apps.accounts.urls"),
    ),

    path(
        "api/catalog/",
        include("apps.catalog.urls"),
    ),

    path(
        "api/cart/",
        include("apps.cart.urls"),
    ),

    path(
        "api/loyalty/",
        include("apps.loyalty.urls"),
    ),

    path(
        "api/orders/",
        include("apps.orders.urls"),
    ),

    path(
        "api/payments/",
        include("apps.payments.urls"),
    ),

    path(
        "api/returns/",
        include("apps.returns.urls"),
    ),

    path(
        "api/reviews/",
        include("apps.reviews.urls"),
    ),

    path(
        "api/admin/",
        include("apps.admin_dashboard.urls"),
    ),

    path(
        "api/admin/analytics/",
        include("apps.analytics.urls"),
    ),

    path(
        "api/admin/inventory/",
        include("apps.catalog.admin_tools.urls"),
    ),

    path(
        "api/consultations/",
        include("apps.consultations.urls"),
    ),

    path(
        "api/editorial/",
        include("apps.editorial.urls"),
    ),

    path(
        "api/admin/consultations/",
        include("apps.consultations.admin_urls"),
    ),
]

if settings.DEBUG and not getattr(settings, "USE_CLOUDINARY_STORAGE", False):
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)