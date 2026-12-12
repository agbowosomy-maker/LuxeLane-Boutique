from django.urls import path

from apps.consultations.views import (
    AvailableConsultationSlotsView,
    MyConsultationBookingsView,
    CreateConsultationBookingView,
    CancelConsultationBookingView,
)

urlpatterns = [
    path(
        "slots/",
        AvailableConsultationSlotsView.as_view(),
        name="consultation-slots",
    ),
    path(
        "bookings/",
        MyConsultationBookingsView.as_view(),
        name="my-consultation-bookings",
    ),
    path(
        "bookings/create/",
        CreateConsultationBookingView.as_view(),
        name="create-consultation-booking",
    ),
    path(
        "bookings/<int:booking_id>/cancel/",
        CancelConsultationBookingView.as_view(),
        name="cancel-consultation-booking",
    ),
]