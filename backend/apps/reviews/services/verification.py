
from apps.orders.models import Order


def has_verified_purchase(user, product):
    return Order.objects.filter(
        user=user,
        payment_status="PAID",
        items__product=product
    ).exists()
