from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.throttling import AnonRateThrottle

from apps.core.services.email_service import queue_email, send_queued_email

User = get_user_model()


class PasswordResetThrottle(AnonRateThrottle):
    rate = "5/hour"


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()

        try:
            validate_email(email)
        except ValidationError:
            # Return 200 to prevent email enumeration, even if invalid
            return Response(
                {"detail": "If that email exists, a reset link has been sent."},
                status=status.HTTP_200_OK,
            )

        try:
            user = User.objects.get(email__iexact=email, is_active=True)
        except User.DoesNotExist:
            # Return 200 to prevent email enumeration
            return Response(
                {"detail": "If that email exists, a reset link has been sent."},
                status=status.HTTP_200_OK,
            )

        # Generate reset token and link
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        
        reset_url = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"

        first_name = user.first_name if user.first_name else "there"

        # Queue the email
        email_record = queue_email(
            recipient=user.email,
            subject="Reset your LuxeLane password",
            template_name="password_reset",
            context={
                "first_name": first_name,
                "reset_url": reset_url,
            },
            idempotency_key=f"password-reset:{uid}:{token}",
        )

        # Trigger the actual send immediately
        send_queued_email(email_record.pk)

        return Response(
            {"detail": "If that email exists, a reset link has been sent."},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        uid = request.data.get("uid", "")
        token = request.data.get("token", "")
        new_password = request.data.get("new_password", "")

        if not uid or not token or not new_password:
            return Response(
                {"detail": "All fields are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user_id = urlsafe_base64_decode(uid).decode()
            user = User.objects.get(pk=user_id, is_active=True)
        except (ValueError, TypeError, User.DoesNotExist):
            return Response(
                {"detail": "This reset link is invalid or expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Check if token is valid
        if not default_token_generator.check_token(user, token):
            return Response(
                {"detail": "This reset link is invalid or expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Apply Django's full password validation policy
        try:
            validate_password(new_password, user=user)
        except ValidationError as e:
            return Response(
                {"detail": e.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Save the new password
        user.set_password(new_password)
        user.save()

        return Response(
            {"detail": "Your password has been successfully reset."},
            status=status.HTTP_200_OK,
        )