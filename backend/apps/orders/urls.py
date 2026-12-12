from django.urls import path

from apps.orders.views import (
    CheckoutView,
    CustomerOrderListView,
    CustomerOrderDetailView,
    GuestOrderLookupView,
    AdminOrderTrackingView,
    OrderReceiptView,
)

urlpatterns = [
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("", CustomerOrderListView.as_view(), name="customer-order-list"),
    path("guest-lookup/", GuestOrderLookupView.as_view(), name="guest-order-lookup"),

    # Receipt route — must come BEFORE the generic <uuid:reference>/ route
    path(
        "<uuid:reference>/receipt/",
        OrderReceiptView.as_view(),
        name="order-receipt",
    ),

    path(
        "<uuid:reference>/",
        CustomerOrderDetailView.as_view(),
        name="customer-order-detail",
    ),

    # Admin route
    path(
        "admin/<uuid:reference>/tracking/",
        AdminOrderTrackingView.as_view(),
        name="admin-order-tracking",
    ),
]