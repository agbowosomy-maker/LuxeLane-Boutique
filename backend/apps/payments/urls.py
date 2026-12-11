
from django.urls import path

from apps.payments.views import (
    PaymentInitialiseView,
    PaymentVerifyView,
    PaystackWebhookView,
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
]
