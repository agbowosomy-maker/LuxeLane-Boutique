
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.consultations.models import ConsultationBooking, ConsultationSlot
from apps.core.throttles import ConsultationRateThrottle

User = get_user_model()


def get_results(data):
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    return data


class ConsultationAPITests(APITestCase):
    def setUp(self):
        # Disable throttling during these functional tests.
        # The throttle itself is tested separately.
        self._original_allow_throttle = ConsultationRateThrottle.allow_request
        ConsultationRateThrottle.allow_request = (
            lambda throttle_self, request, view: True
        )

        self.customer = User.objects.create_user(
            email="cust@example.com",
            password="pwd",
        )
        self.other_customer = User.objects.create_user(
            email="other@example.com",
            password="pwd",
        )
        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="pwd",
        )

        # Create a future slot.
        self.slot = ConsultationSlot.objects.create(
            consultation_type="STYLING",
            starts_at=timezone.now() + timedelta(days=2),
            ends_at=timezone.now() + timedelta(days=2, hours=1),
            capacity=2,
        )

        # URLs.
        self.list_slots_url = reverse("consultation-slots")
        self.create_booking_url = reverse("create-consultation-booking")
        self.my_bookings_url = reverse("my-consultation-bookings")

        self.valid_data = {
            "slot": self.slot.id,
            "full_name": "Ada Okafor",
            "email": "cust@example.com",
            "phone": "08012345678",
            "notes": "Looking forward to it.",
        }

    def tearDown(self):
        ConsultationRateThrottle.allow_request = (
            self._original_allow_throttle
        )
        super().tearDown()

    # --- SLOT LISTING ---

    def test_public_visitor_views_available_slots(self):
        response = self.client.get(self.list_slots_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        slots = get_results(response.data)
        self.assertEqual(len(slots), 1)

    # --- BOOKING CREATION ---

    def test_customer_books_an_available_slot(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            self.create_booking_url,
            self.valid_data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(ConsultationBooking.objects.count(), 1)

    def test_customer_books_a_full_slot(self):
        # Fill the slot (capacity 2).
        ConsultationBooking.objects.create(
            customer=self.customer,
            slot=self.slot,
            full_name="A",
            email="a@a.com",
            phone="123",
            status="CONFIRMED",
        )

        ConsultationBooking.objects.create(
            customer=self.other_customer,
            slot=self.slot,
            full_name="B",
            email="b@b.com",
            phone="123",
            status="CONFIRMED",
        )

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            self.create_booking_url,
            self.valid_data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("fully booked", str(response.data))

    def test_customer_books_a_past_slot(self):
        self.slot.starts_at = timezone.now() - timedelta(days=1)
        self.slot.ends_at = (
            timezone.now() - timedelta(days=1) + timedelta(hours=1)
        )
        self.slot.save()

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            self.create_booking_url,
            self.valid_data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("past", str(response.data))

    def test_customer_books_same_slot_twice(self):
        self.client.force_authenticate(user=self.customer)

        self.client.post(
            self.create_booking_url,
            self.valid_data,
        )

        response = self.client.post(
            self.create_booking_url,
            self.valid_data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("already have a booking", str(response.data))

    # --- VIEWING BOOKINGS ---

    def test_customer_views_own_bookings(self):
        ConsultationBooking.objects.create(
            customer=self.customer,
            slot=self.slot,
            full_name="A",
            email="a@a.com",
            phone="123",
        )

        ConsultationBooking.objects.create(
            customer=self.other_customer,
            slot=self.slot,
            full_name="B",
            email="b@b.com",
            phone="123",
        )

        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.my_bookings_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        bookings = get_results(response.data)

        self.assertEqual(len(bookings), 1)
        self.assertEqual(bookings[0]["full_name"], "A")

    def test_customer_views_another_customers_booking(self):
        booking = ConsultationBooking.objects.create(
            customer=self.other_customer,
            slot=self.slot,
            full_name="B",
            email="b@b.com",
            phone="123",
        )

        cancel_url = reverse(
            "cancel-consultation-booking",
            kwargs={"booking_id": booking.id},
        )

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            cancel_url,
            {"reason": "Try to cancel"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    # --- CANCELLATION ---

    def test_customer_cancels_own_eligible_booking(self):
        booking = ConsultationBooking.objects.create(
            customer=self.customer,
            slot=self.slot,
            full_name="A",
            email="a@a.com",
            phone="123",
        )

        cancel_url = reverse(
            "cancel-consultation-booking",
            kwargs={"booking_id": booking.id},
        )

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            cancel_url,
            {"reason": "Changed my mind"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            ConsultationBooking.Status.CANCELLED,
        )

    def test_customer_cancels_past_appointment(self):
        # Book a slot, then move its start time into the past.
        self.slot.starts_at = timezone.now() + timedelta(hours=1)
        self.slot.save()

        booking = ConsultationBooking.objects.create(
            customer=self.customer,
            slot=self.slot,
            full_name="A",
            email="a@a.com",
            phone="123",
        )

        self.slot.starts_at = timezone.now() - timedelta(hours=1)
        self.slot.save()

        cancel_url = reverse(
            "cancel-consultation-booking",
            kwargs={"booking_id": booking.id},
        )

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            cancel_url,
            {"reason": "Try to cancel"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_customer_cancels_completed_booking(self):
        booking = ConsultationBooking.objects.create(
            customer=self.customer,
            slot=self.slot,
            full_name="A",
            email="a@a.com",
            phone="123",
            status=ConsultationBooking.Status.COMPLETED,
        )

        cancel_url = reverse(
            "cancel-consultation-booking",
            kwargs={"booking_id": booking.id},
        )

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            cancel_url,
            {"reason": "Try to cancel"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    # --- CONCURRENCY ---

    def test_two_customers_compete_for_final_capacity(self):
        # Slot capacity is 2. Fill one spot.
        ConsultationBooking.objects.create(
            customer=self.other_customer,
            slot=self.slot,
            full_name="B",
            email="b@b.com",
            phone="123",
        )

        # Customer takes the second spot.
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            self.create_booking_url,
            self.valid_data,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        # A third customer should not be able to book.
        third_customer = User.objects.create_user(
            email="third@example.com",
            password="pwd",
        )

        self.client.force_authenticate(user=third_customer)

        response = self.client.post(
            self.create_booking_url,
            {
                "slot": self.slot.id,
                "full_name": "C",
                "email": "c@c.com",
                "phone": "123",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
