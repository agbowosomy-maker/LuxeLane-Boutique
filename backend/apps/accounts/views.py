from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from rest_framework import serializers

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    CustomTokenObtainPairSerializer,
)

from .permissions import IsCustomer, IsStoreAdmin


class RegisterView(generics.CreateAPIView):
    """
    Public customer registration endpoint.
    """

    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registration"


class LoginView(TokenObtainPairView):
    """
    Customer login endpoint.
    """

    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


class RefreshView(TokenRefreshView):
    """
    Refreshes an access token.
    """

    permission_classes = [AllowAny]


class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField(
        write_only=True
    )


class LogoutView(APIView):
    """
    Blacklists a refresh token to log out.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = LogoutSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        refresh_token = serializer.validated_data["refresh"]

        try:
            token = RefreshToken(refresh_token)
            if str(token["user_id"]) != str(request.user.pk):
                return Response(
                    {
                        "detail": "You cannot revoke another user's token."
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
            token.blacklist()

        except TokenError:
            return Response(
                {
                    "detail": "Invalid or expired refresh token."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "detail": "Successfully logged out."
            },
            status=status.HTTP_205_RESET_CONTENT
        )


class CurrentUserView(APIView):
    """
    Returns the currently authenticated user's profile.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UserSerializer(request.user)

        return Response(serializer.data)


class CustomerOnlyView(APIView):
    """
    Example endpoint accessible only to customers.
    """

    permission_classes = [
        IsAuthenticated,
        IsCustomer,
    ]

    def get(self, request):
        return Response({
            "message": "Customer access granted.",
            "email": request.user.email,
            "role": request.user.role,
        })


class AdminOnlyView(APIView):
    """
    Example endpoint accessible only to authorised admins.
    """

    permission_classes = [
        IsAuthenticated,
        IsStoreAdmin,
    ]

    def get(self, request):
        return Response({
            "message": "Administrator access granted.",
            "email": request.user.email,
            "role": request.user.role,
        })