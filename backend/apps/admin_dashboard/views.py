
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.admin_dashboard.serializers import (
    DashboardOverviewSerializer,
    AdminRecentOrderSerializer,
)
from apps.admin_dashboard.services import (
    get_dashboard_overview,
    get_recent_orders,
)


class AdminDashboardOverviewView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def get(self, request):
        data = get_dashboard_overview()

        serializer = DashboardOverviewSerializer(data)

        return Response(serializer.data)


class AdminRecentOrdersView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def get(self, request):
        orders = get_recent_orders(limit=8)

        serializer = AdminRecentOrderSerializer(
            orders,
            many=True
        )

        return Response({
            "results": serializer.data
        })


class AdminDashboardHealthView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def get(self, request):
        return Response({
            "status": "operational",
            "message": "LuxeLane administration API is available."
        })
