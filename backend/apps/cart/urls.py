from django.urls import path

from .views import (
    CartView,
    AddCartItemView,
    UpdateCartItemView,
    RemoveCartItemView,
    SaveForLaterView,
    MoveToBagView,
    MergeGuestCartView,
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
]