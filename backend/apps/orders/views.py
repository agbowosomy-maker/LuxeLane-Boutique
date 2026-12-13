
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError as DjangoValidationError
from django.conf import settings
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics, serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import NotFound, ValidationError as DRFValidationError
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle

from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.orders.serializers import (
    CheckoutSerializer,
    OrderListSerializer,
    OrderDetailSerializer,
    OrderTrackingUpdateSerializer,
    OrderReceiptSerializer,
)
from apps.orders.services.checkout import calculate_checkout
from apps.orders.services.status import record_order_status
from apps.orders.permissions import IsLuxeLaneAdmin
from apps.orders.pagination import OrderPagination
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
                    source_cart_id=cart.pk,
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

                OrderStatusHistory.objects.create(
                    order=order,
                    previous_status="",
                    new_status=order.status,
                    note="Order placed successfully.",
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


class CustomerOrderListView(generics.ListAPIView):
    serializer_class = OrderListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = OrderPagination

    def get_queryset(self):
        return (
            Order.objects
            .filter(user=self.request.user)
            .prefetch_related("items")
            .order_by("-created_at")
        )


class CustomerOrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "reference"

    def get_queryset(self):
        return (
            Order.objects
            .filter(user=self.request.user)
            .prefetch_related(
                "items",
                "status_history",
            )
        )


class GuestOrderLookupThrottle(AnonRateThrottle):
    scope = "guest_order_lookup"
    rate = "5/hour"


class GuestOrderLookupSerializer(serializers.Serializer):
    reference = serializers.UUIDField()
    email = serializers.EmailField()


class GuestOrderLookupView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [GuestOrderLookupThrottle]

    def post(self, request):
        serializer = GuestOrderLookupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reference = serializer.validated_data["reference"]
        email = serializer.validated_data["email"]

        try:
            order = (
                Order.objects
                .prefetch_related("items", "status_history")
                .get(
                    reference=reference,
                    email__iexact=email,
                )
            )
        except Order.DoesNotExist:
            return Response(
                {"detail": "No order found with that reference and email."},
                status=status.HTTP_404_NOT_FOUND,
            )

        order_data = OrderDetailSerializer(order).data

        return Response(
            {
                "message": "Order found.",
                "order": order_data,
            },
            status=status.HTTP_200_OK,
        )


class OrderReceiptView(APIView):
    """
    Public receipt endpoint.

    Authenticated users can only view receipts for their own orders.
    Guests must supply an email matching the order email.
    Guest attempts are throttled to prevent email guessing.
    """

    permission_classes = [AllowAny]

    def get_throttles(self):
        if not self.request.user.is_authenticated:
            self.throttle_scope = "guest_order_lookup"
            return [ScopedRateThrottle()]
        return []

    def get(self, request, reference):
        order = get_object_or_404(
            Order.objects.prefetch_related("items"),
            reference=reference,
        )

        if request.user.is_authenticated:
            if order.user_id != request.user.id:
                return Response(
                    {"detail": "Receipt not available."},
                    status=status.HTTP_404_NOT_FOUND,
                )
        else:
            supplied_email = request.query_params.get(
                "email", ""
            ).strip().lower()

            if (
                order.user_id is not None
                or supplied_email != order.email.lower()
            ):
                return Response(
                    {"detail": "Receipt not available."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        serializer = OrderReceiptSerializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminOrderListView(generics.ListAPIView):
    serializer_class = OrderListSerializer
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]
    pagination_class = OrderPagination

    def get_queryset(self):
        queryset = (
            Order.objects
            .prefetch_related("items")
            .order_by("-created_at")
        )

        status_filter = self.request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        payment_status = self.request.query_params.get("payment_status")
        if payment_status:
            queryset = queryset.filter(payment_status=payment_status)

        return queryset


class AdminOrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]
    lookup_field = "reference"

    def get_queryset(self):
        return (
            Order.objects
            .prefetch_related(
                "items",
                "status_history",
            )
        )


class AdminOrderTrackingView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsLuxeLaneAdmin,
    ]

    @transaction.atomic
    def patch(self, request, reference):
        try:
            order = (
                Order.objects
                .select_for_update()
                .get(reference=reference)
            )
        except Order.DoesNotExist:
            raise NotFound("Order not found.")

        serializer = OrderTrackingUpdateSerializer(
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        new_status = data.get("status")

        # An order must be paid before it can be shipped or delivered.
        if new_status in (
            Order.Status.SHIPPED,
            Order.Status.DELIVERED,
        ):
            if order.payment_status != Order.PaymentStatus.PAID:
                raise DRFValidationError(
                    "You cannot dispatch or deliver an unpaid order."
                )

        # A tracking number is required before shipping.
        if new_status == Order.Status.SHIPPED:
            tracking_num = data.get(
                "tracking_number",
                order.tracking_number,
            )

            if not tracking_num:
                raise DRFValidationError(
                    "A tracking number is required before marking an order as shipped."
                )

        # Update courier and tracking details.
        fields_to_update = []

        if "courier_name" in data:
            order.courier_name = data["courier_name"]
            fields_to_update.append("courier_name")

        if "tracking_number" in data:
            order.tracking_number = data["tracking_number"]
            fields_to_update.append("tracking_number")

        if "tracking_url" in data:
            order.tracking_url = data["tracking_url"]
            fields_to_update.append("tracking_url")

        if "estimated_delivery_date" in data:
            order.estimated_delivery_date = data[
                "estimated_delivery_date"
            ]
            fields_to_update.append("estimated_delivery_date")

        if "fulfilment_note" in data:
            order.fulfilment_note = data["fulfilment_note"]
            fields_to_update.append("fulfilment_note")

        # The enclosing transaction rolls back these changes if the
        # requested status transition is invalid.
        if fields_to_update:
            order.save(
                update_fields=fields_to_update + ["updated_at"]
            )

        if new_status and new_status != order.status:

            if (
                new_status == Order.Status.SHIPPED
                and not order.shipped_at
            ):
                order.shipped_at = timezone.now()
                order.save(
                    update_fields=["shipped_at", "updated_at"]
                )

            if (
                new_status == Order.Status.DELIVERED
                and not order.delivered_at
            ):
                order.delivered_at = timezone.now()
                order.save(
                    update_fields=["delivered_at", "updated_at"]
                )

            try:
                order, _ = record_order_status(
                    order=order,
                    new_status=new_status,
                    changed_by=request.user,
                    note=data.get("fulfilment_note", ""),
                )
            except ValueError as exc:
                raise DRFValidationError(str(exc))

        return Response(
            {
                "message": "Order tracking updated successfully.",
                "order": OrderDetailSerializer(order).data,
            },
            status=status.HTTP_200_OK,
        )
