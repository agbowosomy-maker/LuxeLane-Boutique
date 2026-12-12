import uuid

from django.db import transaction
from django.utils import timezone

from apps.cart.models import Cart, CartItem
from apps.cart.services.abandonment import invalidate_open_recovery_logs


def _touch_cart(cart):
    now = timezone.now()
    cart.updated_at = now
    cart.save(update_fields=["updated_at"])
    invalidate_open_recovery_logs(cart)


def get_or_create_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def get_or_create_guest_cart(token):
    cart, _ = Cart.objects.get_or_create(guest_token=token)
    return cart


def get_request_cart(request):
    if request.user and request.user.is_authenticated:
        return get_or_create_user_cart(request.user)

    token = request.headers.get("X-Cart-Token")

    if token:
        try:
            token = uuid.UUID(token)
        except (ValueError, TypeError):
            return None

        return Cart.objects.filter(guest_token=token).first()

    return None


def get_available_stock(item):
    if item.variant:
        return item.variant.stock_quantity

    return getattr(item.product, "stock_quantity", 0)


@transaction.atomic
def add_item(cart, product, variant, quantity):
    if variant and variant.product_id != product.id:
        raise ValueError(
            "The selected variant does not belong to this product."
        )

    item = CartItem.objects.select_for_update().filter(
        cart=cart,
        product=product,
        variant=variant,
        saved_for_later=False,
    ).first()

    current_quantity = item.quantity if item else 0
    new_quantity = current_quantity + quantity

    temporary_item = item

    if temporary_item:
        available = get_available_stock(temporary_item)
    elif variant:
        available = variant.stock_quantity
    else:
        available = getattr(product, "stock_quantity", 0)

    if new_quantity > available:
        raise ValueError(
            f"Only {available} unit(s) are currently available."
        )

    if item:
        item.quantity = new_quantity
        item.save(update_fields=["quantity", "updated_at"])
    else:
        item = CartItem.objects.create(
            cart=cart,
            product=product,
            variant=variant,
            quantity=quantity,
        )

    _touch_cart(cart)

    return item


@transaction.atomic
def merge_guest_cart(user, guest_token):
    guest_cart = Cart.objects.filter(
        guest_token=guest_token
    ).first()

    if not guest_cart:
        return get_or_create_user_cart(user)

    user_cart = get_or_create_user_cart(user)

    guest_items = guest_cart.items.filter(
        saved_for_later=False
    ).select_related("product", "variant")

    merged_any = False

    for guest_item in guest_items:
        try:
            add_item(
                cart=user_cart,
                product=guest_item.product,
                variant=guest_item.variant,
                quantity=guest_item.quantity,
            )
            merged_any = True
        except ValueError:
            # Preserve the valid items already merged.
            # The frontend can refresh and display the remaining items.
            continue

    saved_updated = guest_cart.items.filter(saved_for_later=True).update(
        cart=user_cart
    )

    guest_cart.delete()

    if merged_any or saved_updated:
        _touch_cart(user_cart)

    return user_cart