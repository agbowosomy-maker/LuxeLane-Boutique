from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AbandonedCartLog
from apps.admin_dashboard.permissions import IsLuxeLaneAdmin


class CartRecoveryDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):

        log = get_object_or_404(
            AbandonedCartLog,
            recovery_token=token,
            status=AbandonedCartLog.Status.OPEN,
        )

        if log.expires_at and log.expires_at <= timezone.now():
            return Response(
                {"detail": "This recovery link has expired."},
                status=status.HTTP_410_GONE,
            )

        if log.user_id:
            if (
                not request.user.is_authenticated
                or request.user.id != log.user_id
            ):
                return Response(
                    {
                        "detail": (
                            "Please sign in to the account associated "
                            "with this bag."
                        ),
                        "authentication_required": True,
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        return Response({
            "reference": str(log.id),
            "items": log.cart_snapshot,
            "subtotal": log.subtotal_snapshot,
            "expires_at": log.expires_at,
        })


class RestoreAbandonedCartView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, token):

        with transaction.atomic():

            log = get_object_or_404(
                AbandonedCartLog.objects.select_for_update(),
                recovery_token=token,
                status=AbandonedCartLog.Status.OPEN,
            )

            if log.expires_at and log.expires_at <= timezone.now():
                return Response(
                    {"detail": "This recovery link has expired."},
                    status=status.HTTP_410_GONE,
                )

            if log.user_id:
                if (
                    not request.user.is_authenticated
                    or request.user.id != log.user_id
                ):
                    return Response(
                        {"detail": "Sign in to the correct account."},
                        status=status.HTTP_403_FORBIDDEN,
                    )

            from .services.recovery_restore import restore_cart_snapshot

            cart = restore_cart_snapshot(
                request=request,
                snapshot=log.cart_snapshot,
            )

            if not cart:
                return Response(
                    {"detail": "Unable to restore this bag."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        response = Response({
            "message": "Your saved bag has been restored.",
            "redirect": "/bag",
        })

        if not request.user.is_authenticated and cart.guest_token:
            response["X-Cart-Token"] = str(cart.guest_token)

        return response


class AbandonedCartAnalyticsView(APIView):
    permission_classes = [
        permissions.IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def get(self, request):
        qs = AbandonedCartLog.objects.all()

        counts_by_status = {
            row["status"]: row["count"]
            for row in qs.values("status").annotate(count=Count("id"))
        }

        open_count = counts_by_status.get(AbandonedCartLog.Status.OPEN, 0)
        recovered_count = counts_by_status.get(
            AbandonedCartLog.Status.RECOVERED, 0
        )
        expired_count = counts_by_status.get(AbandonedCartLog.Status.EXPIRED, 0)
        total_logs = open_count + recovered_count + expired_count

        reminders_sent = qs.filter(first_reminder_at__isnull=False).count()
        second_reminders_sent = qs.filter(
            second_reminder_at__isnull=False
        ).count()

        recovered_subtotal = (
            qs.filter(status=AbandonedCartLog.Status.RECOVERED).aggregate(
                total=Sum("subtotal_snapshot")
            )["total"]
            or Decimal("0.00")
        )

        open_subtotal = (
            qs.filter(status=AbandonedCartLog.Status.OPEN).aggregate(
                total=Sum("subtotal_snapshot")
            )["total"]
            or Decimal("0.00")
        )

        recovery_rate = (
            round((recovered_count / total_logs) * 100, 2)
            if total_logs > 0
            else 0.0
        )

        return Response(
            {
                "total_logs": total_logs,
                "open_count": open_count,
                "recovered_count": recovered_count,
                "expired_count": expired_count,
                "first_reminders_sent": reminders_sent,
                "second_reminders_sent": second_reminders_sent,
                "recovered_value": str(recovered_subtotal),
                "open_value": str(open_subtotal),
                "recovery_rate_percent": recovery_rate,
            },
            status=status.HTTP_200_OK,
        )