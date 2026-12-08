from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes,
    throttle_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([])
def api_root(request):
    return Response({
        "name": "LuxeLane Boutique API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/api/health/",
        },
    })


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([])
def health_check(request):
    return Response({
        "status": "ok",
        "service": "LuxeLane Boutique API",
    })