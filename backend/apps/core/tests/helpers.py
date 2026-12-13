from rest_framework.test import APIClient


def authenticated_client(user):
    """
    Returns an APIClient authenticated as the supplied user.
    Uses the project's configured DRF authentication.
    """
    client = APIClient()
    client.force_authenticate(user=user)
    return client