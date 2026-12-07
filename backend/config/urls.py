
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    # Django administration
    path("admin/", admin.site.urls),

    # Main API routes
    path("api/", include("apps.core.urls")),
]
