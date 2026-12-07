from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, LoyaltyAccount


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    ordering = ("email",)

    list_display = (
        "email",
        "first_name",
        "last_name",
        "role",
        "is_staff",
        "is_active",
    )

    list_filter = (
        "role",
        "is_staff",
        "is_active",
    )

    search_fields = (
        "email",
        "first_name",
        "last_name",
    )

    fieldsets = (
        (None, {
            "fields": ("email", "password")
        }),
        ("Personal information", {
            "fields": (
                "first_name",
                "last_name",
                "phone_number",
            )
        }),
        ("Account permissions", {
            "fields": (
                "role",
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            )
        }),
        ("Important dates", {
            "fields": (
                "last_login",
                "date_joined",
            )
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "email",
                "password1",
                "password2",
                "role",
                "is_staff",
                "is_active",
            ),
        }),
    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )


@admin.register(LoyaltyAccount)
class LoyaltyAccountAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "points_balance",
        "tier",
        "created_at",
    )

    list_filter = ("tier",)

    search_fields = ("user__email",)