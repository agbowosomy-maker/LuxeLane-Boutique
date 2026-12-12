from django.urls import path

from apps.consultations.admin_views import (
    AdminConsultationSlotListCreateView,
    AdminConsultationSlotDetailView,
    AdminConsultationBookingListView,
    AdminConsultationBookingUpdateView,
)

urlpatterns = [
    path(
        "slots/",
        AdminConsultationSlotListCreateView.as_view(),
    ),
    path(
        "slots/<int:pk>/",
        AdminConsultationSlotDetailView.as_view(),
    ),
    path(
        "bookings/",
        AdminConsultationBookingListView.as_view(),
    ),
    path(
        "bookings/<int:booking_id>/",
        AdminConsultationBookingUpdateView.as_view(),
    ),
]