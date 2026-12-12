from django.db import models

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate

from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AbandonedCartLog


class AbandonedCartAnalyticsView(APIView):

    permission_classes = [permissions.IsAdminUser]

    def get(self, request):

        queryset = AbandonedCartLog.objects.all()

        summary = queryset.aggregate(
            total=Count("id"),
            recovered=Count(
                "id",
                filter=models.Q(status="RECOVERED"),
            ),
            open=Count(
                "id",
                filter=models.Q(status="OPEN"),
            ),
            expired=Count(
                "id",
                filter=models.Q(status="EXPIRED"),
            ),
            recovered_value=Sum(
                "subtotal_snapshot",
                filter=models.Q(status="RECOVERED"),
            ),
        )

        return Response({
            "summary": summary,
            "recent": list(
                queryset.values(
                    "id",
                    "email",
                    "subtotal_snapshot",
                    "status",
                    "abandoned_at",
                    "first_reminder_at",
                    "second_reminder_at",
                    "recovered_at",
                )[:50]
            ),
        })
