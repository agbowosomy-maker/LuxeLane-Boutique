import uuid
from decimal import Decimal

from django.conf import settings
from django.utils import timezone

from rest_framework import status, permissions
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cart, CartItem, Coupon

from .serializers import (
    AddCartItemSerializer,
    CartItemSerializer,
    UpdateCartItemSerializer,
    CartRecoveryConsentSerializer,
)

from .services import (
    add_item,
    get_or_create_guest_cart,
    get_or_create_user_cart,
    get_request_cart,
    merge_guest_cart,
)
from .services.abandonment import invalidate_open_recovery_logs

from .promotion_services import (
    validate_coupon,
    calculate_coupon_discount,
)


def _touch_cart_after_mutation(cart):
    now = timezone.now()
    cart.updated_at = now
    cart.save(update_fields=["updated_at"])
    invalidate_open_recovery_logs(cart)


def calculate_cart_subtotal(cart):
    subtotal = Decimal("0.00")

    items = cart.items.filter(
        saved_for_later=False
    ).select_related("product", "variant")

    for item in items:
        price = item.product.price

        if item.variant and item.variant.price_override is not None:
            price = item.variant.price_override

        subtotal += Decimal(str(price)) * item.quantity

    return subtotal


def cart_response(cart):
    items = list(
        cart.items.filter(
            saved_for_later=False
        ).select_related(
            "product",
            "variant",
        ).prefetch_related("product__images")
    )

    saved_items = list(
        cart.items.filter(
            saved_for_later=True
        ).select_related(
            "product",
            "variant",
        ).prefetch_related("product__images")
    )

    subtotal = Decimal("0.00")
    item_count = 0

    for item in items:
        price = item.product.price

        if item.variant and item.variant.price_override is not None:
            price = item.variant.price_override

        subtotal += price * item.quantity
        item_count += item.quantity

    coupon_discount = Decimal("0.00")
    coupon_code = None

    if cart.applied_coupon:
        try:
            coupon_discount = validate_coupon(
                cart.applied_coupon,
                subtotal,
                cart.user,
            )
            coupon_code = cart.applied_coupon.code

        except ValueError:
            cart.applied_coupon = None
            cart.save(
                update_fields=["applied_coupon", "updated_at"]
            )
            coupon_discount = Decimal("0.00")

    points_discount = Decimal("0.00")

    if cart.user_id and cart.points_to_redeem:
        from apps.loyalty.services import calculate_points_discount

        try:
            points_discount = calculate_points_discount(
                cart.user,
                cart.points_to_redeem,
                subtotal - coupon_discount,
            )

        except ValueError:
            cart.points_to_redeem = 0
            cart.save(
                update_fields=[
                    "points_to_redeem",
                    "updated_at",
                ]
            )

    gift_wrap_fee = (
        Decimal(str(getattr(settings, "GIFT_WRAP_FEE", 2000)))
        if cart.gift_wrap
        else Decimal("0.00")
    )

    discount_total = min(
        subtotal,
        coupon_discount + points_discount,
    )

    estimated_total = (
        subtotal - discount_total + gift_wrap_fee
    )

    delivery_qualifying_total = subtotal - discount_total

    free_delivery_threshold = Decimal(
        str(getattr(settings, "FREE_DELIVERY_THRESHOLD", 100000))
    )

    remaining = max(
        Decimal("0.00"),
        free_delivery_threshold - delivery_qualifying_total,
    )

    progress = min(
        100,
        int(
            (delivery_qualifying_total / free_delivery_threshold) * 100
        )
        if free_delivery_threshold > 0
        else 100,
    )

    return {
        "cart_id": cart.id,
        "guest_token": (
            str(cart.guest_token) if cart.guest_token else None
        ),
        "items": CartItemSerializer(items, many=True).data,
        "saved_items": CartItemSerializer(
            saved_items,
            many=True,
        ).data,
        "subtotal": str(subtotal),
        "item_count": item_count,
        "free_delivery_threshold": str(free_delivery_threshold),
        "remaining_for_free_delivery": str(remaining),
        "free_delivery_progress": progress,
        "coupon_code": coupon_code,
        "coupon_discount": str(coupon_discount),
        "points_to_redeem": cart.points_to_redeem,
        "points_discount": str(points_discount),
        "gift_wrap": cart.gift_wrap,
        "gift_message": cart.gift_message,
        "gift_wrap_fee": str(gift_wrap_fee),
        "discount_total": str(discount_total),
        "estimated_total": str(estimated_total),
    }


class CartView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cart = get_request_cart(request)

        if not cart:
            if request.user.is_authenticated:
                cart = get_or_create_user_cart(request.user)
            else:
                return Response({
                    "cart_id": None,
                    "guest_token": None,
                    "items": [],
                    "saved_items": [],
                })

        return Response(cart_response(cart))


class AddCartItemView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AddCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = get_request_cart(request)

        if not cart:
            if request.user.is_authenticated:
                cart = get_or_create_user_cart(request.user)
            else:
                cart = get_or_create_guest_cart(uuid.uuid4())

        try:
            item = add_item(
                cart=cart,
                product=serializer.validated_data["product"],
                variant=serializer.validated_data.get("variant"),
                quantity=serializer.validated_data["quantity"],
            )

        except ValueError as error:
            return Response(
                {"detail": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response = Response(
            {
                "item": CartItemSerializer(item).data,
                "cart": cart_response(cart),
            },
            status=status.HTTP_201_CREATED,
        )

        if not request.user.is_authenticated:
            response["X-Cart-Token"] = str(cart.guest_token)

        return response


class UpdateCartItemView(APIView):
    permission_classes = [AllowAny]

    def patch(self, request, item_id):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        item = cart.items.filter(
            id=item_id,
            saved_for_later=False,
        ).select_related("product", "variant").first()

        if not item:
            return Response(
                {"detail": "Cart item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quantity = serializer.validated_data["quantity"]

        if quantity > (
            item.variant.stock_quantity
            if item.variant
            else getattr(item.product, "stock_quantity", 0)
        ):
            return Response(
                {
                    "detail": (
                        "The requested quantity exceeds available stock."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        item.quantity = quantity
        item.save(update_fields=["quantity", "updated_at"])
        _touch_cart_after_mutation(cart)

        return Response(cart_response(cart))


class RemoveCartItemView(APIView):
    permission_classes = [AllowAny]

    def delete(self, request, item_id):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        deleted, _ = cart.items.filter(id=item_id).delete()

        if not deleted:
            return Response(
                {"detail": "Cart item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        _touch_cart_after_mutation(cart)

        return Response(cart_response(cart))


class SaveForLaterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, item_id):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        item = cart.items.filter(
            id=item_id,
            saved_for_later=False,
        ).first()

        if not item:
            return Response(
                {"detail": "Cart item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        item.saved_for_later = True
        item.save(
            update_fields=["saved_for_later", "updated_at"]
        )
        _touch_cart_after_mutation(cart)

        return Response(cart_response(cart))


class MoveToBagView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, item_id):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        item = cart.items.filter(
            id=item_id,
            saved_for_later=True,
        ).first()

        if not item:
            return Response(
                {"detail": "Saved item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        item.saved_for_later = False
        item.save(
            update_fields=["saved_for_later", "updated_at"]
        )
        _touch_cart_after_mutation(cart)

        return Response(cart_response(cart))


class MergeGuestCartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token = request.data.get("guest_token")

        if not token:
            return Response(
                {"detail": "A guest cart token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = uuid.UUID(token)

        except (ValueError, TypeError):
            return Response(
                {"detail": "Invalid guest cart token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart = merge_guest_cart(request.user, token)

        return Response(cart_response(cart))


class ApplyCouponView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Your shopping bag is empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        code = str(
            request.data.get("code", "")
        ).strip().upper()

        if not code:
            return Response(
                {"detail": "Enter a coupon code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            coupon = Coupon.objects.get(code=code)

        except Coupon.DoesNotExist:
            return Response(
                {"detail": "This coupon code is not recognised."},
                status=status.HTTP_404_NOT_FOUND,
            )

        subtotal = calculate_cart_subtotal(cart)

        try:
            discount = validate_coupon(
                coupon,
                subtotal,
                request.user,
            )

        except ValueError as error:
            return Response(
                {"detail": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart.applied_coupon = coupon
        cart.save(
            update_fields=["applied_coupon", "updated_at"]
        )
        _touch_cart_after_mutation(cart)

        return Response({
            "message": "Coupon applied successfully.",
            "coupon_code": coupon.code,
            "discount": str(discount),
            "cart": cart_response(cart),
        })


class RemoveCouponView(APIView):
    permission_classes = [AllowAny]

    def delete(self, request):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        cart.applied_coupon = None
        cart.save(
            update_fields=["applied_coupon", "updated_at"]
        )
        _touch_cart_after_mutation(cart)

        return Response({
            "message": "Coupon removed.",
            "cart": cart_response(cart),
        })


class GiftOptionsView(APIView):
    permission_classes = [AllowAny]

    def patch(self, request):
        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        gift_wrap = request.data.get("gift_wrap")

        if not isinstance(gift_wrap, bool):
            return Response(
                {"detail": "gift_wrap must be true or false."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        gift_message = str(
            request.data.get("gift_message", "")
        ).strip()

        if len(gift_message) > 300:
            return Response(
                {
                    "detail": (
                        "Gift messages cannot exceed 300 characters."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not gift_wrap:
            gift_message = ""

        cart.gift_wrap = gift_wrap
        cart.gift_message = gift_message

        cart.save(update_fields=[
            "gift_wrap",
            "gift_message",
            "updated_at",
        ])

        return Response({
            "message": "Gift options updated.",
            "cart": cart_response(cart),
        })


class RedeemPointsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart = get_or_create_user_cart(request.user)

        try:
            points = int(request.data.get("points", 0))

        except (TypeError, ValueError):
            return Response(
                {"detail": "Enter a valid number of points."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if points < 0:
            return Response(
                {"detail": "Points cannot be negative."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from apps.loyalty.services import calculate_points_discount

        subtotal = calculate_cart_subtotal(cart)
        coupon_discount = Decimal("0.00")

        if cart.applied_coupon:
            try:
                coupon_discount = validate_coupon(
                    cart.applied_coupon,
                    subtotal,
                    request.user,
                )

            except ValueError:
                cart.applied_coupon = None

        eligible_subtotal = max(
            Decimal("0.00"),
            subtotal - coupon_discount,
        )

        try:
            calculate_points_discount(
                request.user,
                points,
                eligible_subtotal,
            )

        except ValueError as error:
            return Response(
                {"detail": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart.points_to_redeem = points
        cart.save(
            update_fields=[
                "points_to_redeem",
                "updated_at",
            ]
        )

        return Response({
            "message": "Reward points updated.",
            "cart": cart_response(cart),
        })


class CartRecoveryConsentView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = CartRecoveryConsentSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        consent = serializer.validated_data["consent"]

        cart = get_request_cart(request)

        if not cart:
            return Response(
                {"detail": "Cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        cart.recovery_email = email
        cart.recovery_email_consent = consent
        cart.recovery_consent_at = (
            timezone.now() if consent else None
        )

        cart.save(
            update_fields=[
                "recovery_email",
                "recovery_email_consent",
                "recovery_consent_at",
                "updated_at",
            ]
        )

        if not consent:
            invalidate_open_recovery_logs(cart)

        return Response(
            {
                "message": "Recovery preferences updated.",
                "recovery_email": cart.recovery_email,
                "recovery_email_consent": cart.recovery_email_consent,
            },
            status=status.HTTP_200_OK,
        )