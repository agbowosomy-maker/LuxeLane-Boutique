from django.urls import path

from .views import (
    CartView,
    AddCartItemView,
    UpdateCartItemView,
    RemoveCartItemView,
    SaveForLaterView,
    MoveToBagView,
    MergeGuestCartView,
    ApplyCouponView,
    RemoveCouponView,
    GiftOptionsView,
    RedeemPointsView,
)

urlpatterns = [
    path("", CartView.as_view(), name="cart"),
    path("items/", AddCartItemView.as_view(), name="cart-add"),
    path(
        "items/<int:item_id>/",
        UpdateCartItemView.as_view(),
        name="cart-update",
    ),
    path(
        "items/<int:item_id>/remove/",
        RemoveCartItemView.as_view(),
        name="cart-remove",
    ),
    path(
        "items/<int:item_id>/save/",
        SaveForLaterView.as_view(),
        name="cart-save",
    ),
    path(
        "items/<int:item_id>/move-to-bag/",
        MoveToBagView.as_view(),
        name="cart-move-to-bag",
    ),
    path("merge/", MergeGuestCartView.as_view(), name="cart-merge"),
    path(
        "redeem-points/",
        RedeemPointsView.as_view(),
        name="cart-redeem-points",
    ),
    path(
        "apply-coupon/",
        ApplyCouponView.as_view(),
        name="cart-apply-coupon",
    ),
    path(
        "remove-coupon/",
        RemoveCouponView.as_view(),
        name="cart-remove-coupon",
    ),
    path(
        "gift-options/",
        GiftOptionsView.as_view(),
        name="cart-gift-options",
    ),
]