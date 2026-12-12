from django.urls import path

from apps.payments.views import (
    PaymentInitialiseView,
    PaymentVerifyView,
    PaystackWebhookView,
    AdminOrderRefundView,
    AdminOrderRefundHistoryView,
)

urlpatterns = [
    path(
        "initialise/",
        PaymentInitialiseView.as_view(),
        name="payment-initialise",
    ),
    path(
        "verify/",
        PaymentVerifyView.as_view(),
        name="payment-verify",
    ),
    path(
        "webhook/",
        PaystackWebhookView.as_view(),
        name="paystack-webhook",
    ),
    # NEW REFUND ROUTES
    path(
        "admin/orders/<uuid:reference>/refund/",
        AdminOrderRefundView.as_view(),
        name="admin-order-refund",
    ),
    path(
        "admin/orders/<uuid:reference>/refunds/",
        AdminOrderRefundHistoryView.as_view(),
        name="admin-order-refund-history",
    ),
]