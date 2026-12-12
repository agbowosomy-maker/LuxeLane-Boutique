from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import CustomerProfile

User = get_user_model()

class PreferencesAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="customer@example.com", password="password123")
        self.profile_url = reverse("customer-profile")

    def test_customer_can_save_empty_preferences(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(self.profile_url, {"preferred_categories": []})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_customer_can_update_multiple_preference_groups(self):
        self.client.force_authenticate(user=self.user)
        data = {
            "preferred_categories": ["Shoes", "Bags"],
            "preferred_sizes": ["M", "L"],
            "preferred_colours": ["Black"]
        }
        response = self.client.patch(self.profile_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        profile = CustomerProfile.objects.get(user=self.user)
        self.assertEqual(profile.preferred_categories, ["Shoes", "Bags"])
        self.assertEqual(profile.preferred_sizes, ["M", "L"])