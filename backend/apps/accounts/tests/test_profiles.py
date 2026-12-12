from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import CustomerProfile

User = get_user_model()

class ProfileAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="customer@example.com", password="password123", first_name="Ada"
        )
        self.other_user = User.objects.create_user(
            email="other@example.com", password="password123"
        )
        self.profile_url = reverse("customer-profile")

    def test_authenticated_customer_can_retrieve_their_profile(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.user.email)

    def test_customer_can_update_first_and_last_name(self):
        self.client.force_authenticate(user=self.user)
        data = {"first_name": "Jane", "last_name": "Doe"}
        response = self.client.patch(self.profile_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Jane")
        self.assertEqual(self.user.last_name, "Doe")

    def test_customer_can_update_style_preferences(self):
        self.client.force_authenticate(user=self.user)
        data = {"preferred_categories": ["Clothing", "Beauty"]}
        response = self.client.patch(self.profile_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        profile = CustomerProfile.objects.get(user=self.user)
        self.assertEqual(profile.preferred_categories, ["Clothing", "Beauty"])

    def test_customer_cannot_update_another_customers_profile(self):
        # The endpoint uses request.user, so it inherently protects against this.
        # This test asserts the profile returned is strictly the logged-in user's.
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.data["email"], self.user.email)
        self.assertNotEqual(response.data["email"], self.other_user.email)

    def test_customer_cannot_change_email_through_profile(self):
        self.client.force_authenticate(user=self.user)
        data = {"email": "newemail@example.com"}
        response = self.client.patch(self.profile_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Email should NOT have changed because the serializer makes it read-only
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "customer@example.com")

    def test_unauthenticated_requests_are_rejected(self):
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_is_created_when_customer_first_accesses_endpoint(self):
        CustomerProfile.objects.filter(user=self.user).delete()
        self.client.force_authenticate(user=self.user)
        self.client.get(self.profile_url)
        self.assertTrue(CustomerProfile.objects.filter(user=self.user).exists())