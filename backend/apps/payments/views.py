import hashlib
import hmac
import json

from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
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

from apps.core.throttles import PaymentRateThrottle


class PaymentInitialiseView(APIView):
    """
    Create or reuse a server-owned payment and initialise
    the transaction with Paystack.
    """

    permission_classes = [AllowAny]
    throttle_classes = [PaymentRateThrottle]

    def post(self, request):
        serializer = PaymentInitialiseSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        order = get_object_or_404(
            Order.objects.select_related("user"),
            reference=data["order_reference"],
        )

        # Account orders must be paid by their owner.
        if order.user_id:

            if not request.user.is_authenticated:
                return Response(
                    {
                        "detail": "Sign in to pay for this order."
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if request.user.pk != order.user_id:
                return Response(
                    {
                        "detail": "You cannot pay for another customer's order."
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        else:
            # Guest orders require the original checkout email.
            supplied_email = (
                data.get("email") or ""
            ).strip().lower()

            if (
                not supplied_email
                or supplied_email != order.email.strip().lower()
            ):
                return Response(
                    {
                        "detail": "Enter the email address used for this order."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        if order.payment_status != Order.PaymentStatus.PENDING:
            return Response(
                {
                    "detail": "This order is not awaiting payment."
                },
                status=status.HTTP_409_CONFLICT,
            )

        if order.status != Order.Status.PENDING_PAYMENT:
            return Response(
                {
                    "detail": "This order cannot be paid in its current state."
                },
                status=status.HTTP_409_CONFLICT,
            )

        if order.total <= 0:
            return Response(
                {
                    "detail": "The order total must be greater than zero."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Lock the order to prevent simultaneous payment attempts.
        with transaction.atomic():

            locked_order = (
                Order.objects
                .select_for_update()
                .get(pk=order.pk)
            )

            payment = (
                Payment.objects
                .select_for_update()
                .filter(
                    order=locked_order,
                    status__in=[
                        Payment.Status.INITIALISED,
                        Payment.Status.PENDING,
                    ],
                )
                .order_by("-created_at")
                .first()
            )

            # Reuse an existing active checkout URL.
            if payment and payment.authorization_url:
                return Response(
                    {
                        "reference": payment.reference,
                        "authorization_url": payment.authorization_url,
                        "access_code": payment.access_code,
                        "amount": str(payment.amount),
                        "currency": payment.currency,
                    },
                    status=status.HTTP_200_OK,
                )

            # Create the local payment before contacting Paystack.
            if payment is None:
                payment = Payment.objects.create(
                    order=locked_order,
                    amount=locked_order.total,
                    currency="NGN",
                    provider="PAYSTACK",
                    status=Payment.Status.INITIALISED,
                )

        try:
            gateway_data = paystack.initialise_transaction(
                payment
            )

        except paystack.PaystackError as exc:

            Payment.objects.filter(
                pk=payment.pk,
                status=Payment.Status.INITIALISED,
            ).update(
                status=Payment.Status.FAILED
            )

            return Response(
                {"detail": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        gateway_reference = gateway_data.get("reference")

        if (
            gateway_reference
            and gateway_reference != payment.reference
        ):
            Payment.objects.filter(
                pk=payment.pk
            ).update(
                status=Payment.Status.FAILED,
                raw_response=gateway_data,
            )

            return Response(
                {
                    "detail": "Paystack returned an unexpected payment reference."
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        payment.authorization_url = gateway_data[
            "authorization_url"
        ]

        payment.access_code = gateway_data.get(
            "access_code",
            "",
        )

        payment.raw_response = gateway_data

        payment.status = Payment.Status.PENDING

        payment.save(
            update_fields=[
                "authorization_url",
                "access_code",
                "raw_response",
                "status",
                "updated_at",
            ]
        )

        return Response(
            {
                "reference": payment.reference,
                "authorization_url": payment.authorization_url,
                "access_code": payment.access_code,
                "amount": str(payment.amount),
                "currency": payment.currency,
            },
            status=status.HTTP_200_OK,
        )


class PaymentVerifyView(APIView):
    """
    Verify a payment directly with Paystack.

    The browser cannot mark an order as paid.
    """

    permission_classes = [AllowAny]
    throttle_classes = [PaymentRateThrottle]

    def post(self, request):

        serializer = PaymentVerifySerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        reference = (
            serializer.validated_data["reference"].strip()
        )

        payment = get_object_or_404(
            Payment.objects.select_related(
                "order",
                "order__user",
            ),
            reference=reference,
        )

        # Account orders require their owner to authenticate.
        if payment.order.user_id:

            if not request.user.is_authenticated:
                return Response(
                    {
                        "detail": "Sign in to verify this order's payment."
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            if request.user.pk != payment.order.user_id:
                return Response(
                    {
                        "detail": "You cannot access this payment."
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        # Already-confirmed payments are idempotent.
        if payment.status == Payment.Status.SUCCESS:
            return Response(
                {
                    "message": "Payment has already been confirmed.",
                    "reference": payment.reference,
                    "order_reference": str(
                        payment.order.reference
                    ),
                    "payment_status": payment.order.payment_status,
                },
                status=status.HTTP_200_OK,
            )

        try:

            verified_data = paystack.verify_transaction(
                reference
            )

            fulfil_successful_payment(
                payment.pk,
                verified_data,
            )

        except paystack.PaystackError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except PaymentVerificationError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment.refresh_from_db()
        payment.order.refresh_from_db()

        if payment.status != Payment.Status.SUCCESS:
            return Response(
                {
                    "detail": "Payment could not be confirmed."
                },
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "message": "Payment verified and order confirmed.",
                "reference": payment.reference,
                "order_reference": str(
                    payment.order.reference
                ),
                "payment_status": payment.order.payment_status,
            },
            status=status.HTTP_200_OK,
        )


class PaystackWebhookView(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        secret = settings.PAYSTACK_SECRET_KEY

        signature = request.headers.get(
            "x-paystack-signature"
        )

        if not secret or not signature:
            return Response(
                {
                    "detail": "Webhook signature could not be authenticated."
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        expected_signature = hmac.new(
            secret.encode("utf-8"),
            request.body,
            hashlib.sha512,
        ).hexdigest()

        if not hmac.compare_digest(
            expected_signature,
            signature,
        ):
            return Response(
                {
                    "detail": "Invalid webhook signature."
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            event = json.loads(request.body)

        except (
            json.JSONDecodeError,
            UnicodeDecodeError,
        ):
            return Response(
                {
                    "detail": "Invalid webhook payload."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        event_type = event.get("event")

        data = event.get("data") or {}

        if event_type == "charge.success":

            reference = data.get("reference")

            if not reference:
                return Response(
                    {
                        "detail": "Missing payment reference."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            payment = (
                Payment.objects
                .select_related("order")
                .filter(reference=reference)
                .first()
            )

            if payment is None:
                return Response(
                    {
                        "detail": "Payment not found."
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

            if payment.status == Payment.Status.SUCCESS:
                return Response(
                    {
                        "message": "Payment event already processed."
                    },
                    status=status.HTTP_200_OK,
                )

            try:

                # Never trust the webhook payload alone.
                verified_data = paystack.verify_transaction(
                    reference
                )

                fulfil_successful_payment(
                    payment.pk,
                    verified_data,
                )

            except paystack.PaystackError:
                return Response(
                    {
                        "detail": "Paystack verification is temporarily unavailable."
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            except PaymentVerificationError as exc:
                return Response(
                    {"detail": str(exc)},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                {
                    "message": "Payment webhook processed."
                },
                status=status.HTTP_200_OK,
            )

        if event_type == "refund.processed":

            provider_ref = data.get("id")

            if not provider_ref:
                return Response(
                    {
                        "detail": "Missing refund provider ID."
                    },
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
                {
                    "message": "Refund webhook processed."
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {
                "message": "Event acknowledged."
            },
            status=status.HTTP_200_OK,
        )


class AdminOrderRefundView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def post(self, request, reference):

        order = get_object_or_404(
            Order,
            reference=reference,
        )

        if order.payment_status != Order.PaymentStatus.PAID:
            return Response(
                {
                    "detail": "Cannot refund an unpaid order."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = AdminRefundRequestSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        payment = order.payments.filter(
            status=Payment.Status.SUCCESS
        ).first()

        if not payment:
            return Response(
                {
                    "detail": "No successful payment found for this order."
                },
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

        except (
            ValidationError,
            DjangoValidationError,
        ) as exc:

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
                {
                    "detail": f"Paystack error: {str(exc)}"
                },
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

    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def get(self, request, reference):

        order = get_object_or_404(
            Order,
            reference=reference,
        )

        refunds = (
            PaymentRefund.objects
            .filter(order=order)
            .order_by("-created_at")
        )

        serializer = AdminRefundSerializer(
            refunds,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )