
from django.conf import settings

from apps.orders.models import Order
from apps.core.services.email_service import queue_email


def queue_dispatch_notification(order_id):

    order = Order.objects.select_related("user").get(
        pk=order_id
    )

    if order.status != "SHIPPED":
        return

    first_name = (
        order.user.first_name
        if order.user and order.user.first_name
        else order.first_name or "there"
    )

    queue_email(
        recipient=order.email,
        subject="Your LuxeLane order is on its way",
        template_name="order_dispatched",
        context={
            "first_name": first_name,
            "order_reference": str(order.reference),
            "tracking_number": order.tracking_number,
            "tracking_url": order.tracking_url,
        },
        idempotency_key=f"dispatch:{order.reference}",
    )


def queue_delivery_notification(order_id):

    order = Order.objects.select_related("user").get(
        pk=order_id
    )

    if order.status != "DELIVERED":
        return

    first_name = (
        order.user.first_name
        if order.user and order.user.first_name
        else order.first_name or "there"
    )

    queue_email(
        recipient=order.email,
        subject="Your LuxeLane order has been delivered",
        template_name="order_delivered",
        context={
            "first_name": first_name,
            "order_reference": str(order.reference),
            "order_url": (
                f"{settings.FRONTEND_URL}/order/"
                f"{order.reference}"
            ),
        },
        idempotency_key=f"delivery:{order.reference}",
    )
