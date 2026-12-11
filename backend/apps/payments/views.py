import json
import hmac
import hashlib

from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.payments.serializers import (
    PaymentInitialiseSerializer,
    PaymentVerifySerializer,
)
from apps.payments.services.paystack import (
    PaystackError,
    initialise_transaction,
    verify_transaction,
)
from apps.payments.services.fulfilment import (
    fulfil_successful_payment,
    PaymentVerificationError,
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

        data = serializer.validated_data

        try:
            with transaction.atomic():
                order = (
                    Order.objects
                    .select_for_update()
                    .get(reference=data["order_reference"])
                )

                if request.user.is_authenticated:
                    if order.user_id != request.user.id:
                        return Response(
                            {"detail": "You cannot pay for this order."},
                            status=status.HTTP_403_FORBIDDEN,
                        )
                else:
                    supplied_email = data.get("email", "").strip().lower()

                    if not supplied_email:
                        return Response(
                            {"detail": "Order email is required."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    if supplied_email != order.email.strip().lower():
                        return Response(
                            {"detail": "Order details could not be verified."},
                            status=status.HTTP_403_FORBIDDEN,
                        )

                if order.payment_status == Order.PaymentStatus.PAID:
                    return Response(
                        {"detail": "This order has already been paid."},
                        status=status.HTTP_409_CONFLICT,
                    )

                if order.status != Order.Status.PENDING_PAYMENT:
                    return Response(
                        {"detail": "This order is not awaiting payment."},
                        status=status.HTTP_409_CONFLICT,
                    )

                if order.total <= 0:
                    return Response(
                        {"detail": "Invalid order total."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                payment = Payment.objects.create(
                    order=order,
                    amount=order.total,
                    currency="NGN",
                    status=Payment.Status.INITIALISED,
                )

            # Call Paystack after the database transaction has committed.
            result = initialise_transaction(payment)

            payment.authorization_url = result["authorization_url"]
            payment.access_code = result.get("access_code", "")
            payment.status = Payment.Status.PENDING
            payment.raw_response = result
            payment.save(
                update_fields=[
                    "authorization_url",
                    "access_code",
                    "status",
                    "raw_response",
                    "updated_at",
                ]
            )

            return Response(
                {
                    "message": "Payment initialised successfully.",
                    "reference": payment.reference,
                    "authorization_url": payment.authorization_url,
                    "access_code": payment.access_code,
                },
                status=status.HTTP_200_OK,
            )

        except Order.DoesNotExist:
            return Response(
                {"detail": "Order not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        except PaystackError as exc:
            if "payment" in locals():
                payment.status = Payment.Status.FAILED
                payment.gateway_response = str(exc)[:255]
                payment.save(
                    update_fields=[
                        "status",
                        "gateway_response",
                        "updated_at",
                    ]
                )

            return Response(
                {"detail": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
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

        reference = serializer.validated_data["reference"]

        try:
            payment = Payment.objects.select_related(
                "order", "order__user"
            ).get(reference=reference)
        except Payment.DoesNotExist:
            return Response(
                {"detail": "Payment reference not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # If already paid, return success immediately
        if payment.status == Payment.Status.SUCCESS:
            return Response(
                {"message": "Payment already verified.", "status": "success"},
                status=status.HTTP_200_OK,
            )

        try:
            # Verify with Paystack API
            result = verify_transaction(reference)
            
            if result.get("status") != "success":
                return Response(
                    {"detail": "Payment was not successful."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Fulfil the order
            fulfil_successful_payment(payment, result)
            
            return Response(
                {"message": "Payment verified and order fulfilled.", "status": "success"},
                status=status.HTTP_200_OK,
            )

        except PaystackError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except PaymentVerificationError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class PaystackWebhookView(APIView):
    """
    Webhook endpoint for Paystack.
    Paystack sends a POST request to this URL when a payment is successful.
    """
    permission_classes = [AllowAny]
    
    # Disable CSRF for webhook since Paystack won't provide a CSRF token
    authentication_classes = []

    def post(self, request):
        # 1. Verify the webhook signature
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

        # 2. Parse the payload
        try:
            event = json.loads(payload)
        except json.JSONDecodeError:
            return Response(
                {"detail": "Invalid JSON payload."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Handle the event
        if event.get("event") != "charge.success":
            return Response(
                {"message": "Event acknowledged."},
                status=status.HTTP_200_OK,
            )

        reference = event.get("data", {}).get("reference")
        if not reference:
            return Response(
                {"detail": "Missing payment reference."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            payment = Payment.objects.get(reference=reference)
            
            # Do not trust the webhook's success event alone.
            # Independently verify the transaction with Paystack.
            verified_data = verify_transaction(reference)
            
            # Fulfil the order
            fulfil_successful_payment(payment, verified_data)
            
        except Payment.DoesNotExist:
            return Response(
                {"detail": "Payment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except PaystackError:
            return Response(
                {"detail": "Payment verification is temporarily unavailable."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except PaymentVerificationError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"message": "Webhook processed successfully."},
            status=status.HTTP_200_OK,
        )