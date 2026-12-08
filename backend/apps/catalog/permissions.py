from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(BasePermission):
    """
    Allows everyone to read public catalogue information.

    Only authorised administrators can modify catalogue records.
    """

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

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