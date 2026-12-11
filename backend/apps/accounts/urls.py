from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    RefreshView,
    LogoutView,
    CurrentUserView,
)
from .views import (
    RegisterView,
    LoginView,
    RefreshView,
    LogoutView,
    CurrentUserView,
    CustomerOnlyView,
    AdminOnlyView,
)
from apps.accounts.password_reset import (
    PasswordResetRequestView,
    PasswordResetConfirmView,
)



urlpatterns = [
    path(
        "register/",
        RegisterView.as_view(),
        name="register"
    ),

    path(
        "login/",
        LoginView.as_view(),
        name="login"
    ),

    path(
        "refresh/",
        RefreshView.as_view(),
        name="token-refresh"
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout"
    ),

    path(
        "me/",
        CurrentUserView.as_view(),
        name="current-user"
    ),

    path(
    "customer-area/",
    CustomerOnlyView.as_view(),
    name="customer-area"
),

path(
    "admin-area/",
    AdminOnlyView.as_view(),
    name="admin-area"
), 

  path(
        "password-reset/",
        PasswordResetRequestView.as_view(),
        name="password-reset",
    ),
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
]