from datetime import date, timedelta
from decimal import Decimal

from django.db.models import (
    Sum,
    Count,
    F,
    Case,
    When,
    DecimalField,
    Value,
)
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from django.core.exceptions import ValidationError

from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment


ZERO = Decimal("0.00")


def get_date_range(params):
    """
    Return a validated date range.

    Defaults to the last 30 days.
    Maximum permitted range: 365 days.
    """

    today = timezone.localdate()

    start_value = params.get("start_date")
    end_value = params.get("end_date")

    try:
        end_date = (
            date.fromisoformat(end_value)
            if end_value
            else today
        )

        start_date = (
            date.fromisoformat(start_value)
            if start_value
            else end_date - timedelta(days=29)
        )

    except (ValueError, TypeError):
        raise ValidationError(
            "Dates must use YYYY-MM-DD format."
        )

    if start_date > end_date:
        raise ValidationError(
            "Start date cannot be after end date."
        )

    if (end_date - start_date).days > 364:
        raise ValidationError(
            "The maximum reporting period is 365 days."
        )

    if end_date > today:
        raise ValidationError(
            "Future dates cannot be selected."
        )

    return start_date, end_date


def get_filtered_orders(start_date, end_date):
    return Order.objects.filter(
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
    )


def get_paid_orders(start_date, end_date):
    """
    Fetch orders that generated revenue (PAID or fully REFUNDED).
    Fully refunded orders must still count towards gross revenue,
    otherwise gross revenue would incorrectly drop when a refund occurs.
    """
    return get_filtered_orders(
        start_date,
        end_date,
    ).filter(
        payment_status__in=["PAID", "REFUNDED"]
    )


def get_revenue_summary(start_date, end_date):
    paid_orders = get_paid_orders(
        start_date,
        end_date,
    )

    gross_revenue = (
        paid_orders.aggregate(
            total=Sum("total")
        )["total"]
        or ZERO
    )

    payment_records = Payment.objects.filter(
        order__in=paid_orders
    )

    # A fully refunded payment is counted as its full
    # amount if refunded_amount has not yet been populated.
    refund_expression = Case(
        When(
            status="REFUNDED",
            then=F("amount"),
        ),
        default=F("refunded_amount"),
        output_field=DecimalField(
            max_digits=12,
            decimal_places=2,
        ),
    )

    refund_total = (
        payment_records.aggregate(
            total=Sum(refund_expression)
        )["total"]
        or ZERO
    )

    net_revenue = gross_revenue - refund_total

    paid_order_count = paid_orders.count()

    average_order_value = (
        gross_revenue / paid_order_count
        if paid_order_count
        else ZERO
    )

    return {
        "gross_revenue": gross_revenue,
        "refund_total": refund_total,
        "net_revenue": net_revenue,
        "paid_orders": paid_order_count,
        "average_order_value": average_order_value,
    }


def get_order_summary(start_date, end_date):
    orders = get_filtered_orders(
        start_date,
        end_date,
    )

    return {
        "total_orders": orders.count(),
        # Note: This is a separate count just for pending vs paid status distribution
        "paid_orders": orders.filter(
            payment_status__in=["PAID", "REFUNDED"]
        ).count(),
        "pending_payment": orders.filter(
            payment_status="PENDING"
        ).count(),
        "failed_payments": orders.filter(
            payment_status="FAILED"
        ).count(),
    }


def get_delivery_summary(start_date, end_date):
    orders = get_filtered_orders(
        start_date,
        end_date,
    )

    statuses = orders.values("status").annotate(
        count=Count("id")
    ).order_by("status")

    methods = orders.values(
        "delivery_method"
    ).annotate(
        count=Count("id")
    ).order_by("delivery_method")

    return {
        "by_status": list(statuses),
        "by_method": list(methods),
        "delivered": orders.filter(
            status="DELIVERED"
        ).count(),
        "shipped": orders.filter(
            status="SHIPPED"
        ).count(),
        "processing": orders.filter(
            status="PROCESSING"
        ).count(),
        "cancelled": orders.filter(
            status="CANCELLED"
        ).count(),
    }


def get_sales_trend(start_date, end_date, group_by="day"):
    orders = get_paid_orders(
        start_date,
        end_date,
    )

    if group_by == "month":
        date_expression = TruncMonth("created_at")
    else:
        date_expression = TruncDate("created_at")

    results = (
        orders
        .annotate(period=date_expression)
        .values("period")
        .annotate(
            revenue=Sum("total"),
            orders=Count("id"),
        )
        .order_by("period")
    )

    return [
        {
            "date": item["period"].isoformat(),
            "revenue": item["revenue"] or ZERO,
            "orders": item["orders"],
        }
        for item in results
    ]


def get_product_breakdown(start_date, end_date):
    # Use the same logic as get_paid_orders to include REFUNDED
    paid_items = OrderItem.objects.filter(
        order__payment_status__in=["PAID", "REFUNDED"],
        order__created_at__date__gte=start_date,
        order__created_at__date__lte=end_date,
    )

    categories = (
        paid_items
        .values("product__category__name")
        .annotate(
            revenue=Sum("line_total"),
            units_sold=Sum("quantity"),
        )
        .order_by("-revenue")[:10]
    )

    brands = (
        paid_items
        .values("product__brand__name")
        .annotate(
            revenue=Sum("line_total"),
            units_sold=Sum("quantity"),
        )
        .order_by("-revenue")[:10]
    )

    return {
        "categories": [
            {
                "name": item["product__category__name"] or "Uncategorised",
                "revenue": item["revenue"] or ZERO,
                "units_sold": item["units_sold"] or 0,
            }
            for item in categories
        ],
        "brands": [
            {
                "name": item["product__brand__name"] or "Unbranded",
                "revenue": item["revenue"] or ZERO,
                "units_sold": item["units_sold"] or 0,
            }
            for item in brands
        ],
    }