from django.shortcuts import get_object_or_404

from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.exceptions import ValidationError

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin

from apps.returns.models import (
    ReturnRequest,
    ReturnItemInspection,
)

from apps.returns.services.inventory import (
    restock_returned_item,
)


class AdminReturnListView(ListAPIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    # Replace with your existing Phase 18 admin return serializer.
    serializer_class = None

    def get_queryset(self):
        return (
            ReturnRequest.objects
            .select_related("order")
            .order_by("-created_at")
        )


class AdminReturnRestockView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def post(self, request, inspection_id):
        inspection = get_object_or_404(
            ReturnItemInspection,
            pk=inspection_id,
        )

        try:
            result = restock_returned_item(
                inspection.id,
                request.user,
            )
        except ValidationError as error:
            raise ValidationError(error.messages)

        return Response({
            "message": "Returned item restocked successfully.",
            "stock_restored": result.stock_restored,
        })