from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from django.db import transaction

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.consultations.models import ConsultationSlot, ConsultationBooking
from apps.consultations.serializers import (
    ConsultationSlotSerializer,
    ConsultationBookingSerializer,
    ConsultationCancellationSerializer,
)
from apps.consultations.services.booking import create_booking, cancel_booking
from apps.core.services.email_service import queue_email, send_queued_email

# NEW: Import throttles
from apps.core.throttles import ConsultationRateThrottle


class AvailableConsultationSlotsView(generics.ListAPIView):
    serializer_class = ConsultationSlotSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = ConsultationSlot.objects.filter(
            is_active=True,
            starts_at__gt=timezone.now(),
        )
        consultation_type = self.request.query_params.get("type")
        if consultation_type:
            queryset = queryset.filter(consultation_type=consultation_type)
        return queryset.order_by("starts_at")


class MyConsultationBookingsView(generics.ListAPIView):
    serializer_class = ConsultationBookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            ConsultationBooking.objects
            .filter(customer=self.request.user)
            .select_related("slot")
            .order_by("-created_at")
        )


class CreateConsultationBookingView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ConsultationRateThrottle]  # UPDATED

    def post(self, request):
        serializer = ConsultationBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            booking = create_booking(
                customer=request.user,
                slot_id=data["slot"].id,
                full_name=data["full_name"],
                email=data["email"],
                phone=data["phone"],
                notes=data.get("notes", ""),
            )
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_400_BAD_REQUEST)

        # Point E: Queue confirmation email ONLY after DB commit
        transaction.on_commit(
            lambda: self._send_booking_created_email(booking)
        )

        return Response(
            ConsultationBookingSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )

    def _send_booking_created_email(self, booking):
        email_record = queue_email(
            recipient=booking.email,
            subject="Your LuxeLane Consultation is Confirmed",
            template_name="consultation_booked",
            context={
                "first_name": booking.full_name.split()[0],
                "slot_title": booking.slot.get_consultation_type_display(),
                "slot_time": booking.slot.starts_at.strftime("%d %b %Y, %I:%M %p"),
                "reference": str(booking.reference),
            },
            idempotency_key=f"consultation-booked:{booking.reference}",
        )
        send_queued_email(email_record.pk)


class CancelConsultationBookingView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ConsultationRateThrottle]  # UPDATED

    def post(self, request, booking_id):
        serializer = ConsultationCancellationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            booking = cancel_booking(
                booking_id=booking_id,
                customer=request.user,
                reason=serializer.validated_data.get("reason", ""),
            )
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_400_BAD_REQUEST)

        # Point E: Queue cancellation email ONLY after DB commit
        transaction.on_commit(
            lambda: self._send_booking_cancelled_email(booking)
        )

        return Response(
            ConsultationBookingSerializer(booking).data,
            status=status.HTTP_200_OK,
        )

    def _send_booking_cancelled_email(self, booking):
        email_record = queue_email(
            recipient=booking.email,
            subject="Your LuxeLane Consultation has been Cancelled",
            template_name="consultation_cancelled",
            context={
                "first_name": booking.full_name.split()[0],
                "slot_title": booking.slot.get_consultation_type_display(),
                "slot_time": booking.slot.starts_at.strftime("%d %b %Y, %I:%M %p"),
                "reference": str(booking.reference),
            },
            idempotency_key=f"consultation-cancelled:{booking.reference}",
        )
        send_queued_email(email_record.pk)