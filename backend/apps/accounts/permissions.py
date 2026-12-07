
from rest_framework.permissions import BasePermission


class IsCustomer(BasePermission):
    """
    Allows authenticated customers to access an endpoint.
    """

    message = "Customer access is required."

    def has_permission(self, request, view):

        user = request.user

        return bool(
            user
            and user.is_authenticated
            and user.role == "CUSTOMER"
            and not user.is_staff
        )


class IsStoreAdmin(BasePermission):
    """
    Allows authorised LuxeLane administrators.
    """

    message = "Administrator access is required."

    def has_permission(self, request, view):

        user = request.user

        return bool(
            user
            and user.is_authenticated
            and (
                user.is_superuser
                or (
                    user.is_staff
                    and user.role == "ADMIN"
                )
            )
        )
