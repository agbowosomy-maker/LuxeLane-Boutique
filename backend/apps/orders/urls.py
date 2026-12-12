from django.urls import path

from apps.orders.views import (
    CheckoutView,
    CustomerOrderListView,
    CustomerOrderDetailView,
    GuestOrderLookupView,
    AdminOrderTrackingView,
    OrderReceiptView,
    AdminOrderListView,
    AdminOrderDetailView,
)

from apps.payments.views import (
    AdminOrderRefundView,
    AdminOrderRefundHistoryView,
)

urlpatterns = [
    # Customer
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("", CustomerOrderListView.as_view(), name="customer-order-list"),
    path("guest-lookup/", GuestOrderLookupView.as_view(), name="guest-order-lookup"),
    path("<uuid:reference>/receipt/", OrderReceiptView.as_view(), name="order-receipt"),
    path("<uuid:reference>/", CustomerOrderDetailView.as_view(), name="customer-order-detail"),

    # Admin
    path("admin/", AdminOrderListView.as_view(), name="admin-order-list"),
    
    # Specific Admin Actions (Must go BEFORE the generic detail route)
    path(
        "admin/<uuid:reference>/tracking/",
        AdminOrderTrackingView.as_view(),
        name="admin-order-tracking",
    ),
    path(
        "admin/<uuid:reference>/refund/",
        AdminOrderRefundView.as_view(),
        name="admin-order-refund",
    ),
    path(
        "admin/<uuid:reference>/refunds/",
        AdminOrderRefundHistoryView.as_view(),
        name="admin-order-refund-history",
    ),
    
    # Generic Admin Detail (Must go LAST)
    path(
        "admin/<str:reference>/",
        AdminOrderDetailView.as_view(),
        name="admin-order-detail",
    ),
]