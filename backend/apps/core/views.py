
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request):
    """
    Provides basic information about the LuxeLane API.
    """

    return Response({
        "name": "LuxeLane Boutique API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/api/health/",
        },
    })


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """
    Checks whether the Django API service is responding.
    """

    return Response({
        "status": "ok",
        "service": "LuxeLane Boutique API",
    })
