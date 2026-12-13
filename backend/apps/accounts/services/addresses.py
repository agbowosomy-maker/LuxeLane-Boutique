
from django.db import transaction

from apps.accounts.models import CustomerAddress


@transaction.atomic
def save_customer_address(user, validated_data, make_default=False):
    """
    Create an address for a user.

    The first saved address automatically becomes the user's default
    address. A user can also explicitly make a new address the default.
    """
    validated_data = validated_data.copy()

    should_be_default = (
        make_default
        or validated_data.get("is_default", False)
        or not CustomerAddress.objects.filter(user=user).exists()
    )

    if should_be_default:
        CustomerAddress.objects.filter(
            user=user,
            is_default=True,
        ).update(is_default=False)

        validated_data["is_default"] = True

    return CustomerAddress.objects.create(
        user=user,
        **validated_data,
    )


@transaction.atomic
def set_default_address(user, address_id):
    """
    Set one of the user's addresses as the default address.
    """
    address = CustomerAddress.objects.select_for_update().get(
        pk=address_id,
        user=user,
    )

    CustomerAddress.objects.filter(
        user=user,
        is_default=True,
    ).exclude(
        pk=address.pk,
    ).update(
        is_default=False,
    )

    if not address.is_default:
        address.is_default = True
        address.save(update_fields=["is_default"])

    return address
