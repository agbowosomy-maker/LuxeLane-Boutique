
import hashlib
import hmac
import json

from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.orders.models import Order
from apps.payments.models import Payment, PaymentRefund
from apps.payments.serializers import (
    AdminRefundRequestSerializer,
    AdminRefundSerializer,
    PaymentInitialiseSerializer,
    PaymentVerifySerializer,
)
from apps.payments.services import paystack
from apps.payments.services.fulfilment import (
    PaymentVerificationError,
    fulfil_successful_payment,
)
from apps.payments.services.refund_workflow import (
    complete_refund,
    reserve_refund,
    submit_refund,
)


class PaymentInitialiseView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PaymentInitialiseSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            serializer.validated_data,
            status=status.HTTP_200_OK,
        )


class PaymentVerifyView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PaymentVerifySerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            serializer.validated_data,
            status=status.HTTP_200_OK,
        )


class PaystackWebhookView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        paystack_secret = settings.PAYSTACK_SECRET_KEY
        signature = request.headers.get("x-paystack-signature")

        if not signature:
            return Response(
                {"detail": "Missing webhook signature."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        payload = request.body

        computed_signature = hmac.new(
            paystack_secret.encode("utf-8"),
            payload,
            hashlib.sha512,
        ).hexdigest()

        if not hmac.compare_digest(computed_signature, signature):
            return Response(
                {"detail": "Invalid webhook signature."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            event = json.loads(payload)
        except json.JSONDecodeError:
            return Response(
                {"detail": "Invalid JSON payload."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        event_type = event.get("event")
        data = event.get("data", {})

        if event_type == "charge.success":
            reference = data.get("reference")

            if not reference:
                return Response(
                    {"detail": "Missing reference."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            try:
                payment = Payment.objects.select_related("order").get(
                    reference=reference
                )
            except Payment.DoesNotExist:
                return Response(
                    {"detail": "Payment not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if (
                payment.status == Payment.Status.SUCCESS
                or payment.order.payment_status == Order.PaymentStatus.PAID
            ):
                return Response(
                    {"message": "Payment was already processed."},
                    status=status.HTTP_200_OK,
                )

            try:
                verified_data = paystack.verify_transaction(reference)

                fulfil_successful_payment(
                    payment.pk,
                    verified_data,
                )

            except paystack.PaystackError:
                return Response(
                    {"detail": "Verification unavailable."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            except PaymentVerificationError as exc:
                return Response(
                    {"detail": str(exc)},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                {"message": "Payment webhook processed."},
                status=status.HTTP_200_OK,
            )

        if event_type == "refund.processed":
            provider_ref = data.get("id")

            if not provider_ref:
                return Response(
                    {"detail": "Missing refund provider ID."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            refund = PaymentRefund.objects.filter(
                provider_reference=str(provider_ref),
                status=PaymentRefund.Status.PROCESSING,
            ).first()

            if refund:
                try:
                    complete_refund(
                        refund.pk,
                        provider_reference=str(provider_ref),
                    )
                except DjangoValidationError as exc:
                    return Response(
                        {"detail": str(exc)},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            return Response(
                {"message": "Refund webhook processed."},
                status=status.HTTP_200_OK,
            )

        return Response(
            {"message": "Event acknowledged."},
            status=status.HTTP_200_OK,
        )


class AdminOrderRefundView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def post(self, request, reference):
        order = get_object_or_404(
            Order,
            reference=reference,
        )

        # Reject unpaid orders before looking up a payment
        # or making any request to Paystack.
        if order.payment_status != Order.PaymentStatus.PAID:
            return Response(
                {"detail": "Cannot refund an unpaid order."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = AdminRefundRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Only successfully paid payment records can be refunded.
        payment = order.payments.filter(
            status=Payment.Status.SUCCESS
        ).first()

        if not payment:
            return Response(
                {"detail": "No successful payment found for this order."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            refund = reserve_refund(
                payment_id=payment.pk,
                amount=serializer.validated_data["amount"],
                reason=serializer.validated_data["reason"],
                admin_user=request.user,
            )

            refund = submit_refund(refund.pk)

        except (ValidationError, DjangoValidationError) as exc:
            detail = (
                exc.messages
                if hasattr(exc, "messages")
                else str(exc)
            )

            return Response(
                {"detail": detail},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except paystack.PaystackError as exc:
            return Response(
                {"detail": f"Paystack error: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(
            {
                "message": "Refund request submitted successfully.",
                "refund": AdminRefundSerializer(refund).data,
            },
            status=status.HTTP_200_OK,
        )


class AdminOrderRefundHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def get(self, request, reference):
        order = get_object_or_404(
            Order,
            reference=reference,
        )

        refunds = PaymentRefund.objects.filter(
            order=order
        ).order_by("-created_at")

        serializer = AdminRefundSerializer(
            refunds,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )
