import json
import hmac
import hashlib

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework.exceptions import ValidationError

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin
from apps.orders.models import Order
from apps.payments.models import Payment, PaymentRefund
from apps.payments.serializers import (
    PaymentInitialiseSerializer,
    PaymentVerifySerializer,
    AdminRefundRequestSerializer,
    AdminRefundSerializer,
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
from apps.payments.services.refund_workflow import (
    reserve_refund,
    submit_refund,
)


class PaymentInitialiseView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # ... (Keep your existing PaymentInitialiseView exactly as it was) ...
        serializer = PaymentInitialiseSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        # ... rest of the logic ...
        pass # Placeholder to keep code clean


class PaymentVerifyView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # ... (Keep your existing PaymentVerifyView exactly as it was) ...
        pass


class PaystackWebhookView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        # 1. Verify signature
        paystack_secret = settings.PAYSTACK_SECRET_KEY
        signature = request.headers.get("x-paystack-signature")
        if not signature:
            return Response({"detail": "Missing webhook signature."}, status=status.HTTP_401_UNAUTHORIZED)
            
        payload = request.body
        computed_signature = hmac.new(
            paystack_secret.encode("utf-8"),
            payload,
            hashlib.sha512,
        ).hexdigest()
        
        if not hmac.compare_digest(computed_signature, signature):
            return Response({"detail": "Invalid webhook signature."}, status=status.HTTP_401_UNAUTHORIZED)

        # 2. Parse payload
        try:
            event = json.loads(payload)
        except json.JSONDecodeError:
            return Response({"detail": "Invalid JSON payload."}, status=status.HTTP_400_BAD_REQUEST)

        event_type = event.get("event")
        data = event.get("data", {})

        # --- HANDLE PAYMENT SUCCESS ---
        if event_type == "charge.success":
            reference = data.get("reference")
            if not reference:
                return Response({"detail": "Missing reference."}, status=status.HTTP_400_BAD_REQUEST)

            try:
                payment = Payment.objects.get(reference=reference)
                verified_data = verify_transaction(reference)
                fulfil_successful_payment(payment, verified_data)
            except Payment.DoesNotExist:
                return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)
            except PaystackError:
                return Response({"detail": "Verification unavailable."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
            except PaymentVerificationError as exc:
                return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

            return Response({"message": "Payment webhook processed."}, status=status.HTTP_200_OK)

        # --- HANDLE REFUND PROCESSED ---
        elif event_type == "refund.processed":
            # Paystack sends the refund ID or the transaction reference
            provider_ref = data.get("id")
            transaction_ref = data.get("transaction", {}).get("reference")

            if not provider_ref:
                return Response({"detail": "Missing refund provider ID."}, status=status.HTTP_400_BAD_REQUEST)

            # Find the pending refund by provider reference or transaction ref
            refund = PaymentRefund.objects.filter(
                provider_reference=provider_ref, 
                status=PaymentRefund.Status.PENDING
            ).first()

            if refund:
                refund.status = PaymentRefund.Status.SUCCESS
                refund.completed_at = timezone.now()
                refund.save()

                # Update Payment totals
                payment = refund.payment
                payment.refunded_amount += refund.amount
                payment.last_refunded_at = timezone.now()
                
                # Check if fully refunded
                if payment.refunded_amount >= payment.amount:
                    payment.status = Payment.Status.REFUNDED
                    payment.order.payment_status = Order.PaymentStatus.REFUNDED
                    payment.order.status = Order.Status.REFUNDED
                    payment.order.save(update_fields=["payment_status", "status"])
                payment.save()

            return Response({"message": "Refund webhook processed."}, status=status.HTTP_200_OK)

        return Response({"message": "Event acknowledged."}, status=status.HTTP_200_OK)


# --- NEW ADMIN REFUND VIEWS ---

class AdminOrderRefundView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def post(self, request, reference):
        order = get_object_or_404(Order, reference=reference)
        
        serializer = AdminRefundRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # 1. Create the pending refund record (reserve)
            refund = reserve_refund(
                order=order,
                amount=serializer.validated_data["amount"],
                reason=serializer.validated_data["reason"],
                requested_by=request.user
            )
            
            # 2. Submit to Paystack
            submit_refund(refund)
            
        except ValidationError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except PaystackError as e:
            return Response({"detail": f"Paystack error: {str(e)}"}, status=status.HTTP_502_BAD_GATEWAY)

        return Response(
            {
                "message": "Refund processed successfully.",
                "refund": AdminRefundSerializer(refund).data
            },
            status=status.HTTP_200_OK
        )


class AdminOrderRefundHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsLuxeLaneAdmin]

    def get(self, request, reference):
        order = get_object_or_404(Order, reference=reference)
        refunds = PaymentRefund.objects.filter(order=order).order_by("-created_at")
        
        serializer = AdminRefundSerializer(refunds, many=True)
        return Response(serializer.data)