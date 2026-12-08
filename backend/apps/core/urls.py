
from django.urls import path
from .views import api_root, health_check


urlpatterns = [
    path("", api_root, name="core-api-root"),  # Changed from "api-root"
    path("health/", health_check, name="health-check"),
]

