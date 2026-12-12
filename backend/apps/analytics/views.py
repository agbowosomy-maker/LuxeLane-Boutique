from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from apps.admin_dashboard.permissions import IsLuxeLaneAdmin

from .services import (
    get_date_range,
    get_revenue_summary,
    get_order_summary,
    get_delivery_summary,
    get_sales_trend,
    get_product_breakdown,
)


class AdminAnalyticsBaseView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    def get_dates(self, request):
        try:
            return get_date_range(request.query_params)
        except DjangoValidationError as error:
            raise ValidationError(error.messages)


class AdminAnalyticsOverviewView(AdminAnalyticsBaseView):

    def get(self, request):
        start_date, end_date = self.get_dates(request)

        data = {
            "start_date": start_date,
            "end_date": end_date,
            "revenue": get_revenue_summary(
                start_date,
                end_date,
            ),
            "orders": get_order_summary(
                start_date,
                end_date,
            ),
            "delivery": get_delivery_summary(
                start_date,
                end_date,
            ),
        }

        return Response(data)


class AdminSalesTrendView(AdminAnalyticsBaseView):

    def get(self, request):
        start_date, end_date = self.get_dates(request)

        group_by = request.query_params.get(
            "group_by",
            "day",
        )

        if group_by not in ["day", "month"]:
            raise ValidationError({
                "group_by": "Choose either day or month."
            })

        data = get_sales_trend(
            start_date,
            end_date,
            group_by,
        )

        return Response({
            "group_by": group_by,
            "results": data,
        })


class AdminProductBreakdownView(AdminAnalyticsBaseView):

    def get(self, request):
        start_date, end_date = self.get_dates(request)

        data = get_product_breakdown(
            start_date,
            end_date,
        )

        return Response(data)