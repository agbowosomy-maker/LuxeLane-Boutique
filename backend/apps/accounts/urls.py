from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    RefreshView,
    LogoutView,
    CurrentUserView,
    CustomerOnlyView,
    AdminOnlyView,
    CustomerProfileView,
    CustomerAddressListCreateView,
    CustomerAddressDetailView,
    SetDefaultAddressView,
    WishlistListView,
    WishlistToggleView,
    WishlistRemoveView,
    GenerateWishlistShareView,
    PublicWishlistView,
    CloseAccountView,  # <-- NEW IMPORT
)

from apps.accounts.password_reset import (
    PasswordResetRequestView,
    PasswordResetConfirmView,
)

urlpatterns = [
    # ---------------------------------------------------------
    # AUTHENTICATION
    # ---------------------------------------------------------
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("refresh/", RefreshView.as_view(), name="token-refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("me/close/", CloseAccountView.as_view(), name="close-account"), # <-- NEW ROUTE

    # ---------------------------------------------------------
    # PERMISSION TEST ROUTES
    # ---------------------------------------------------------
    path("customer-area/", CustomerOnlyView.as_view(), name="customer-area"),
    path("admin-area/", AdminOnlyView.as_view(), name="admin-area"),

    # ---------------------------------------------------------
    # PASSWORD RESET
    # ---------------------------------------------------------
    path("password-reset/", PasswordResetRequestView.as_view(), name="password-reset"),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),

    # ---------------------------------------------------------
    # CUSTOMER PROFILE & ADDRESSES
    # ---------------------------------------------------------
    path("profile/", CustomerProfileView.as_view(), name="customer-profile"),
    path("addresses/", CustomerAddressListCreateView.as_view(), name="address-list"),
    path("addresses/<int:pk>/", CustomerAddressDetailView.as_view(), name="address-detail"),
    path("addresses/<int:address_id>/default/", SetDefaultAddressView.as_view(), name="address-default"),

    # ---------------------------------------------------------
    # WISHLIST
    # ---------------------------------------------------------
    path("wishlist/", WishlistListView.as_view(), name="wishlist"),
    path(
        "wishlist/toggle/<int:product_id>/",
        WishlistToggleView.as_view(),
        name="wishlist-toggle"
    ),
    path(
        "wishlist/<int:item_id>/remove/",
        WishlistRemoveView.as_view(),
        name="wishlist-remove"
    ),

    # ---------------------------------------------------------
    # WISHLIST SHARING
    # ---------------------------------------------------------
    path(
        "wishlist/share/",
        GenerateWishlistShareView.as_view(),
        name="wishlist-share"
    ),
    path(
        "wishlist/shared/<uuid:share_id>/",
        PublicWishlistView.as_view(),
        name="wishlist-public"
    ),
]