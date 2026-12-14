
from rest_framework.permissions import BasePermission


class IsLuxeLaneAdmin(BasePermission):
    """
    Allows access only to active, authenticated
    LuxeLane staff administrators.
    """

    message = "Administrator access is required."

    def has_permission(self, request, view):
        user = request.user

        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.is_staff
        )