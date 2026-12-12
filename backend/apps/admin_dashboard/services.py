
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum

from apps.catalog.models import Product
from apps.orders.models import Order


User = get_user_model()


def get_dashboard_overview():
    """
    Returns the core summary figures for the admin dashboard.
    """

    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    total_products = Product.objects.count()

    total_orders = Order.objects.count()

    pending_orders = Order.objects.filter(
        status="PENDING_PAYMENT"
    ).count()

    paid_orders = Order.objects.filter(
        payment_status="PAID"
    )

    total_revenue = paid_orders.aggregate(
        total=Sum("total")
    )["total"] or Decimal("0.00")

    return {
        "total_customers": total_customers,
        "total_products": total_products,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "total_revenue": total_revenue,
    }


def get_recent_orders(limit=8):
    """
    Returns a limited list of recent orders.
    """

    return Order.objects.select_related(
        "user"
    ).prefetch_related(
        "items"
    ).order_by(
        "-created_at"
    )[:limit]
