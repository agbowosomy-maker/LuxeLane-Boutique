from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.consultations.models import (
    ConsultationSlot,
    ConsultationBooking,
)
from apps.consultations.serializers import (
    ConsultationSlotSerializer,
    ConsultationBookingSerializer,
)


class AdminConsultationSlotListCreateView(
    generics.ListCreateAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = ConsultationSlotSerializer
    queryset = ConsultationSlot.objects.all().order_by("starts_at")


class AdminConsultationSlotDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = ConsultationSlotSerializer
    queryset = ConsultationSlot.objects.all()


class AdminConsultationBookingListView(
    generics.ListAPIView
):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    serializer_class = ConsultationBookingSerializer

    def get_queryset(self):
        queryset = (
            ConsultationBooking.objects
            .select_related("customer", "slot")
            .order_by("-created_at")
        )

        booking_status = self.request.query_params.get("status")

        if booking_status:
            queryset = queryset.filter(status=booking_status)

        return queryset


class AdminConsultationBookingUpdateView(APIView):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def patch(self, request, booking_id):

        booking = ConsultationBooking.objects.filter(
            id=booking_id
        ).first()

        if not booking:
            return Response(
                {"detail": "Booking not found."},
                status=404,
            )

        new_status = request.data.get("status")

        allowed_statuses = [
            ConsultationBooking.Status.PENDING,
            ConsultationBooking.Status.CONFIRMED,
            ConsultationBooking.Status.COMPLETED,
            ConsultationBooking.Status.CANCELLED,
        ]

        if new_status not in allowed_statuses:
            return Response(
                {"detail": "Invalid booking status."},
                status=400,
            )

        booking.status = new_status
        booking.save(update_fields=["status", "updated_at"])

        return Response(
            ConsultationBookingSerializer(booking).data
        )