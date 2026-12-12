from django.db.models import Q

from rest_framework.generics import (
    ListAPIView,
    RetrieveAPIView,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.orders.models import Order
from apps.orders.serializers import OrderDetailSerializer


class AdminOrderListView(ListAPIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = OrderDetailSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "status",
        "payment_status",
        "delivery_method",
    ]

    search_fields = [
        "reference",
        "email",
        "first_name",
        "last_name",
        "phone",
    ]

    ordering_fields = [
        "created_at",
        "total",
        "status",
    ]

    ordering = ["-created_at"]

    def get_queryset(self):
        return (
            Order.objects
            .select_related("user")
            .prefetch_related("items", "status_history")
            .all()
        )


class AdminOrderDetailView(RetrieveAPIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = OrderDetailSerializer
    lookup_field = "reference"

    def get_queryset(self):
        return (
            Order.objects
            .select_related("user")
            .prefetch_related("items", "status_history")
            .all()
        )