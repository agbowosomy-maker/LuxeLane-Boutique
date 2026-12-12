
from django.db import transaction

from apps.accounts.models import CustomerAddress


@transaction.atomic
def save_customer_address(user, address, make_default=False):
    address.user = user

    if make_default or not CustomerAddress.objects.filter(
        user=user
    ).exists():
        CustomerAddress.objects.filter(
            user=user,
            is_default=True
        ).exclude(pk=address.pk).update(is_default=False)

        address.is_default = True

    address.save()
    return address


@transaction.atomic
def set_default_address(user, address_id):
    address = CustomerAddress.objects.select_for_update().get(
        pk=address_id,
        user=user
    )

    CustomerAddress.objects.filter(
        user=user,
        is_default=True
    ).exclude(pk=address.pk).update(is_default=False)

    address.is_default = True
    address.save(update_fields=["is_default", "updated_at"])

    return address
