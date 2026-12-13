from rest_framework.throttling import AnonRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    scope = "login"


class RegistrationRateThrottle(AnonRateThrottle):
    scope = "registration"


class CheckoutRateThrottle(AnonRateThrottle):
    scope = "checkout"


class PaymentRateThrottle(AnonRateThrottle):
    scope = "payment"


class GuestLookupRateThrottle(AnonRateThrottle):
    scope = "guest_lookup"


class ReviewRateThrottle(AnonRateThrottle):
    scope = "reviews"


class ConsultationRateThrottle(AnonRateThrottle):
    scope = "consultations"