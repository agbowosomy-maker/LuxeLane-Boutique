import uuid
from decimal import Decimal
from django.conf import settings

from django.db import transaction
from django.db.models import Prefetch
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cart, CartItem
from .serializers import (
    AddCartItemSerializer,
    CartItemSerializer,
    UpdateCartItemSerializer,
)
from .services import (
    add_item,
    get_or_create_guest_cart,
    get_or_create_user_cart,
    merge_guest_cart,
)


def get_request_cart(request):
    if request.user and request.user.is_authenticated:
        return get_or_create_user_cart(request.user)

    token = request.headers.get("X-Cart-Token")

    if token:
        try:
            token = uuid.UUID(token)
        except ValueError:
            return None

        return Cart.objects.filter(guest_token=token).first()

    return None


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

    free_delivery_threshold = Decimal(
        str(getattr(settings, "FREE_DELIVERY_THRESHOLD", 100000))
    )

    remaining = max(
        Decimal("0.00"),
        free_delivery_threshold - subtotal,
    )

    progress = min(
        100,
        int((subtotal / free_delivery_threshold) * 100)
        if free_delivery_threshold > 0 else 100,
    )

    return {
        "cart_id": cart.id,
        "guest_token": str(cart.guest_token) if cart.guest_token else None,
        "items": CartItemSerializer(items, many=True).data,
        "saved_items": CartItemSerializer(saved_items, many=True).data,
        "subtotal": str(subtotal),
        "item_count": item_count,
        "free_delivery_threshold": str(free_delivery_threshold),
        "remaining_for_free_delivery": str(remaining),
        "free_delivery_progress": progress,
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
                {"detail": "The requested quantity exceeds available stock."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        item.quantity = quantity
        item.save(update_fields=["quantity", "updated_at"])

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
        item.save(update_fields=["saved_for_later", "updated_at"])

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
        item.save(update_fields=["saved_for_later", "updated_at"])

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