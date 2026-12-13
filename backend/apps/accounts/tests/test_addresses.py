
from django.urls import reverse
from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import CustomerAddress


User = get_user_model()


class AddressAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="customer@example.com",
            password="password123",
        )

        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="password123",
        )

        self.address_url = reverse("address-list")

        self.valid_data = {
            "address_type": "HOME",
            "state": "Rivers",
            "city": "Port Harcourt",
            "street_address": "12 Example Street",
            "landmark": "Near the park",
            "is_default": True,
        }

    def test_customer_can_create_an_address(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.address_url,
            self.valid_data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            CustomerAddress.objects.count(),
            1,
        )

    def test_customer_can_retrieve_their_own_addresses(self):
        CustomerAddress.objects.create(
            user=self.user,
            **self.valid_data,
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.address_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)

    def test_customer_can_update_their_own_address(self):
        address = CustomerAddress.objects.create(
            user=self.user,
            **self.valid_data,
        )

        self.client.force_authenticate(user=self.user)

        detail_url = reverse(
            "address-detail",
            kwargs={"pk": address.pk},
        )

        response = self.client.patch(
            detail_url,
            {"city": "Lagos"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        address.refresh_from_db()

        self.assertEqual(address.city, "Lagos")

    def test_customer_can_delete_their_own_address(self):
        address = CustomerAddress.objects.create(
            user=self.user,
            **self.valid_data,
        )

        self.client.force_authenticate(user=self.user)

        detail_url = reverse(
            "address-detail",
            kwargs={"pk": address.pk},
        )

        response = self.client.delete(detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertEqual(
            CustomerAddress.objects.count(),
            0,
        )

    def test_customer_can_set_a_default_address(self):
        address = CustomerAddress.objects.create(
            user=self.user,
            **self.valid_data,
        )

        address.is_default = False
        address.save(update_fields=["is_default"])

        self.client.force_authenticate(user=self.user)

        default_url = reverse(
            "address-default",
            kwargs={"address_id": address.pk},
        )

        response = self.client.post(default_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        address.refresh_from_db()

        self.assertTrue(address.is_default)

    def test_setting_new_default_removes_previous_default(self):
        first_address_data = self.valid_data.copy()
        first_address_data["is_default"] = True

        second_address_data = self.valid_data.copy()
        second_address_data["is_default"] = False

        addr1 = CustomerAddress.objects.create(
            user=self.user,
            **first_address_data,
        )

        addr2 = CustomerAddress.objects.create(
            user=self.user,
            **second_address_data,
        )

        self.client.force_authenticate(user=self.user)

        default_url = reverse(
            "address-default",
            kwargs={"address_id": addr2.pk},
        )

        response = self.client.post(default_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        addr1.refresh_from_db()
        addr2.refresh_from_db()

        self.assertFalse(addr1.is_default)
        self.assertTrue(addr2.is_default)

    def test_customer_cannot_access_another_customers_address(self):
        address = CustomerAddress.objects.create(
            user=self.other_user,
            **self.valid_data,
        )

        self.client.force_authenticate(user=self.user)

        detail_url = reverse(
            "address-detail",
            kwargs={"pk": address.pk},
        )

        response = self.client.get(detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_unauthenticated_requests_are_rejected(self):
        response = self.client.get(self.address_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
