from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError
from django.conf import settings

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from apps.orders.models import Order, OrderItem
from apps.orders.serializers import CheckoutSerializer
from apps.orders.services.checkout import calculate_checkout
from apps.core.services.email_service import queue_email, send_queued_email

from apps.cart.services import get_request_cart


class CheckoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with transaction.atomic():
                cart = get_request_cart(request)

                if cart is None:
                    return Response(
                        {"detail": "Your shopping bag could not be found."},
                        status=status.HTTP_404_NOT_FOUND,
                    )

                cart = type(cart).objects.select_for_update().get(pk=cart.pk)

                if request.user.is_authenticated:
                    if cart.user_id and cart.user_id != request.user.id:
                        return Response(
                            {"detail": "This shopping bag does not belong to you."},
                            status=status.HTTP_403_FORBIDDEN,
                        )

                totals = calculate_checkout(
                    cart,
                    serializer.validated_data["delivery_method"],
                )

                data = serializer.validated_data

                order = Order.objects.create(
                    user=(
                        request.user
                        if request.user.is_authenticated
                        else None
                    ),
                    email=data["email"],
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    phone=data["phone"],
                    state=data.get("state", ""),
                    city=data.get("city", ""),
                    street_address=data.get("street_address", ""),
                    landmark=data.get("landmark", ""),
                    delivery_method=data["delivery_method"],
                    pickup_location=data.get("pickup_location", ""),
                    delivery_instructions=data.get("delivery_instructions", ""),
                    customer_note=data.get("customer_note", ""),
                    subtotal=totals["subtotal"],
                    coupon_code=(
                        totals["coupon"].code
                        if totals["coupon"]
                        else ""
                    ),
                    coupon_discount=totals["coupon_discount"],
                    points_redeemed=totals["points_redeemed"],
                    points_discount=totals["points_discount"],
                    gift_wrap=totals["gift_wrap"],
                    gift_message=totals["gift_message"],
                    gift_wrap_fee=totals["gift_wrap_fee"],
                    delivery_fee=totals["delivery_fee"],
                    total=totals["total"],
                    status=Order.Status.PENDING_PAYMENT,
                    payment_status=Order.PaymentStatus.PENDING,
                )

                order_items = []

                for item in totals["items"]:
                    product = item.product
                    variant = item.variant

                    unit_price = (
                        variant.price_override
                        if variant and variant.price_override is not None
                        else product.price
                    )

                    brand_name = (
                        product.brand.name
                        if product.brand
                        else ""
                    )

                    variant_description = ""

                    if variant:
                        variant_description = (
                            variant.color_or_shade_name
                            or variant.size
                            or variant.colour
                            or variant.shade
                            or ""
                        )

                    order_items.append(
                        OrderItem(
                            order=order,
                            product=product,
                            variant=variant,
                            product_name=product.name,
                            brand_name=brand_name,
                            sku=variant.sku if variant else "",
                            variant_description=variant_description,
                            unit_price_at_purchase=unit_price,
                            quantity=item.quantity,
                            line_total=unit_price * item.quantity,
                        )
                    )

                OrderItem.objects.bulk_create(order_items)

            user = order.user
            first_name = (
                user.first_name
                if user and user.first_name
                else "there"
            )

            email_record = queue_email(
                recipient=order.email,
                subject=f"LuxeLane order received - {order.reference}",
                template_name="order_confirmation",
                context={
                    "first_name": first_name,
                    "order_reference": str(order.reference),
                    "order_total": f"₦{order.total:,.2f}",
                    "payment_status": order.payment_status,
                    "order_url": (
                        f"{settings.FRONTEND_URL}/order/"
                        f"{order.reference}"
                    ),
                },
                idempotency_key=f"order-confirmation:{order.reference}",
            )

            # Trigger the actual send
            send_queued_email(email_record.pk)

            return Response(
                {
                    "message": "Your order has been created.",
                    "order": {
                        "reference": str(order.reference),
                        "status": order.status,
                        "payment_status": order.payment_status,
                        "subtotal": str(order.subtotal),
                        "coupon_discount": str(order.coupon_discount),
                        "points_discount": str(order.points_discount),
                        "gift_wrap_fee": str(order.gift_wrap_fee),
                        "delivery_fee": str(order.delivery_fee),
                        "total": str(order.total),
                        "delivery_method": order.delivery_method,
                        "created_at": order.created_at,
                    },
                    "next_step": "payment",
                },
                status=status.HTTP_201_CREATED,
            )

        except DjangoValidationError as exc:
            detail = getattr(exc, "messages", [str(exc)])
            return Response(
                {"detail": detail},
                status=status.HTTP_400_BAD_REQUEST,
            )