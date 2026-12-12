import json

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import AnonRateThrottle

from apps.orders.models import Order, OrderItem
from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.catalog.admin_tools.services import update_variant_stock

from .models import (
    ReturnRequest,
    ReturnRequestItem,
    ReturnEvidence,
    ReturnStatusHistory,
)
from .serializers import ReturnRequestSerializer
from .services.eligibility import check_return_eligibility
from .services.quantity import validate_remaining_return_quantity


class GuestReturnThrottle(AnonRateThrottle):
    rate = "5/hour"


class CustomerReturnListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ReturnRequestSerializer

    def get_queryset(self):
        return (
            ReturnRequest.objects
            .filter(customer=self.request.user)
            .select_related("order")
            .prefetch_related(
                "items",
                "evidence",
                "status_history",
            )
        )


class CustomerReturnDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ReturnRequestSerializer
    lookup_field = "reference"

    def get_queryset(self):
        return ReturnRequest.objects.filter(
            customer=self.request.user
        ).prefetch_related(
            "items",
            "evidence",
            "status_history",
        )


class CreateReturnRequestView(APIView):
    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    permission_classes = [permissions.AllowAny]
    throttle_classes = [GuestReturnThrottle]

    def post(self, request):

        order_reference = request.data.get("order_reference")
        email = request.data.get("email", "").strip().lower()

        if not order_reference:
            return Response(
                {"detail": "Order reference is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = get_object_or_404(
            Order.objects.select_related("user"),
            reference=order_reference,
        )

        if request.user.is_authenticated:
            if order.user_id != request.user.id:
                return Response(
                    {"detail": "You cannot return another customer's order."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            customer = request.user
        else:
            if order.user_id is not None or email != order.email.lower():
                return Response(
                    {"detail": "Order details could not be verified."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            customer = None

        eligible, message = check_return_eligibility(order)

        if not eligible:
            return Response(
                {"detail": message},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            items_data = request.data.get("items", [])

            if isinstance(items_data, str):
                items_data = json.loads(items_data)

            if not isinstance(items_data, list) or not items_data:
                return Response(
                    {"detail": "Select at least one item."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            with transaction.atomic():

                locked_order = (
                    Order.objects
                    .select_for_update()
                    .get(pk=order.pk)
                )

                eligible, message = check_return_eligibility(
                    locked_order
                )

                if not eligible:
                    return Response(
                        {"detail": message},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                return_request = ReturnRequest.objects.create(
                    order=locked_order,
                    customer=customer,
                    customer_email=locked_order.email,
                    request_type=request.data.get("request_type", "RETURN"),
                    reason=request.data.get("reason", ""),
                    description=request.data.get("description", ""),
                    customer_preference=request.data.get(
                        "customer_preference",
                        "REFUND",
                    ),
                )

                seen_ids = set()

                for entry in items_data:

                    if not isinstance(entry, dict):
                        raise ValueError("Invalid item payload.")

                    order_item = (
                        OrderItem.objects
                        .select_for_update()
                        .get(
                            pk=entry["order_item"],
                            order=locked_order,
                        )
                    )

                    quantity = int(entry["quantity"])

                    if order_item.pk in seen_ids:
                        raise ValueError(
                            "An item cannot be selected twice."
                        )

                    seen_ids.add(order_item.pk)

                    validate_remaining_return_quantity(
                        order_item,
                        quantity,
                    )

                    ReturnRequestItem.objects.create(
                        return_request=return_request,
                        order_item=order_item,
                        quantity=quantity,
                        item_reason=entry.get("item_reason", ""),
                    )

                ReturnStatusHistory.objects.create(
                    return_request=return_request,
                    previous_status="",
                    new_status="SUBMITTED",
                    note="Return request submitted by customer.",
                    changed_by=customer,
                )

                uploaded_files = request.FILES.getlist("evidence")

                if len(uploaded_files) > 5:
                    raise ValueError(
                        "You can upload a maximum of five evidence images."
                    )

                for uploaded_file in uploaded_files:

                    if uploaded_file.size > 5 * 1024 * 1024:
                        raise ValueError(
                            "Each evidence image must be 5 MB or smaller."
                        )

                    if uploaded_file.content_type not in [
                        "image/jpeg",
                        "image/png",
                        "image/webp",
                    ]:
                        raise ValueError(
                            "Only JPG, PNG and WebP images are accepted."
                        )

                    ReturnEvidence.objects.create(
                        return_request=return_request,
                        image=uploaded_file,
                    )

            return Response(
                {
                    "message": "Your request has been submitted.",
                    "reference": str(return_request.reference),
                    "status": return_request.status,
                },
                status=status.HTTP_201_CREATED,
            )

        except (ValueError, KeyError, TypeError) as error:
            return Response(
                {"detail": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class AdminReturnListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated, IsLuxeLaneAdmin]
    serializer_class = ReturnRequestSerializer

    def get_queryset(self):
        queryset = ReturnRequest.objects.select_related(
            "order",
            "customer",
        ).prefetch_related(
            "items",
            "evidence",
            "status_history",
        )

        selected_status = self.request.query_params.get("status")

        if selected_status:
            queryset = queryset.filter(status=selected_status)

        return queryset


class AdminReturnUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsLuxeLaneAdmin]

    ALLOWED_TRANSITIONS = {
        "SUBMITTED": ["UNDER_REVIEW", "APPROVED", "REJECTED"],
        "UNDER_REVIEW": ["APPROVED", "REJECTED"],
        "APPROVED": ["IN_TRANSIT", "ITEM_RECEIVED", "CANCELLED"],
        "IN_TRANSIT": ["ITEM_RECEIVED"],
        "ITEM_RECEIVED": ["INSPECTED"],
        "INSPECTED": ["REFUND_PENDING", "COMPLETED"],
        "REFUND_PENDING": ["COMPLETED"],
    }

    def patch(self, request, reference):

        new_status = request.data.get("status")
        note = request.data.get("admin_note", "")

        # Fields for the inspection phase
        inspection_note = request.data.get("inspection_note", "")
        is_restockable = request.data.get("is_restockable", False)

        with transaction.atomic():

            return_request = get_object_or_404(
                ReturnRequest.objects.select_for_update(),
                reference=reference,
            )

            allowed = self.ALLOWED_TRANSITIONS.get(
                return_request.status,
                [],
            )

            if new_status not in allowed:
                return Response(
                    {"detail": f"Cannot transition from {return_request.status} to {new_status}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            previous_status = return_request.status

            return_request.status = new_status

            if note:
                return_request.admin_note = note

            if new_status == "INSPECTED":
                return_request.inspection_note = inspection_note
                return_request.is_restockable = is_restockable

            if new_status in ["UNDER_REVIEW", "APPROVED", "REJECTED"]:
                return_request.reviewed_by = request.user
                return_request.reviewed_at = timezone.now()

            if new_status == "COMPLETED":
                return_request.completed_at = timezone.now()

            return_request.save()

            ReturnStatusHistory.objects.create(
                return_request=return_request,
                previous_status=previous_status,
                new_status=new_status,
                note=note or inspection_note,
                changed_by=request.user,
            )

        return Response({
            "message": "Return request updated.",
            "status": return_request.status,
        })


class AdminReturnRestockView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsLuxeLaneAdmin]

    def post(self, request, inspection_id):
        with transaction.atomic():
            return_request = get_object_or_404(
                ReturnRequest.objects.select_for_update().prefetch_related(
                    "items__order_item__variant"
                ),
                pk=inspection_id,
            )

            if not return_request.is_restockable:
                return Response(
                    {"detail": "This return is not marked as restockable."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            restocked_items = []

            for item in return_request.items.all():
                variant = item.order_item.variant
                if variant is not None:
                    new_quantity = variant.stock_quantity + item.quantity
                    update_variant_stock(
                        variant.id,
                        new_quantity,
                        changed_by=request.user,
                        reason=f"Restocked from return {return_request.reference}",
                    )
                    restocked_items.append({
                        "variant_id": variant.id,
                        "sku": variant.sku,
                        "added_quantity": item.quantity,
                        "new_stock_quantity": new_quantity,
                    })

            ReturnStatusHistory.objects.create(
                return_request=return_request,
                previous_status=return_request.status,
                new_status=return_request.status,
                note="Items restocked into inventory after inspection.",
                changed_by=request.user,
            )

        return Response(
            {
                "message": "Inventory restocked successfully.",
                "restocked_items": restocked_items,
            },
            status=status.HTTP_200_OK,
        )