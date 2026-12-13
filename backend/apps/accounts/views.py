import uuid

from django.shortcuts import get_object_or_404

from rest_framework import generics, status, serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from apps.catalog.models import Product

from .models import (
    CustomerProfile,
    CustomerAddress,
    WishlistItem,
)

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    CustomTokenObtainPairSerializer,
    CustomerProfileSerializer,
    CustomerAddressSerializer,
    WishlistItemSerializer,
)

from .permissions import IsCustomer, IsStoreAdmin

from .services.addresses import (
    save_customer_address,
    set_default_address,
)

from apps.core.throttles import (
    LoginRateThrottle,
    RegistrationRateThrottle,
)


# ---------------------------------------------------------
# AUTHENTICATION VIEWS
# ---------------------------------------------------------

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    throttle_classes = [RegistrationRateThrottle]


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]
    throttle_classes = [LoginRateThrottle]


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(write_only=True)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        refresh_token = serializer.validated_data["refresh"]

        try:
            token = RefreshToken(refresh_token)

            if str(token["user_id"]) != str(request.user.pk):
                return Response(
                    {
                        "detail": (
                            "You cannot revoke another user's token."
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

            token.blacklist()

        except TokenError:
            return Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"detail": "Successfully logged out."},
            status=status.HTTP_205_RESET_CONTENT,
        )


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class CustomerOnlyView(APIView):
    permission_classes = [IsAuthenticated, IsCustomer]

    def get(self, request):
        return Response({
            "message": "Customer access granted.",
            "email": request.user.email,
            "role": request.user.role,
        })


class AdminOnlyView(APIView):
    permission_classes = [IsAuthenticated, IsStoreAdmin]

    def get(self, request):
        return Response({
            "message": "Administrator access granted.",
            "email": request.user.email,
            "role": request.user.role,
        })


# ---------------------------------------------------------
# CUSTOMER PROFILE
# ---------------------------------------------------------

class CustomerProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get_profile(self, user):
        profile, _ = CustomerProfile.objects.get_or_create(user=user)
        return profile

    def get(self, request):
        profile = self.get_profile(request.user)
        serializer = CustomerProfileSerializer(profile)
        return Response(serializer.data)

    def patch(self, request):
        profile = self.get_profile(request.user)
        serializer = CustomerProfileSerializer(
            profile,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# ---------------------------------------------------------
# CUSTOMER ADDRESSES
# ---------------------------------------------------------

class CustomerAddressListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CustomerAddressSerializer
    pagination_class = None

    def get_queryset(self):
        return CustomerAddress.objects.filter(
            user=self.request.user
        ).order_by("-is_default", "-id")

    def perform_create(self, serializer):
        address = save_customer_address(
            user=self.request.user,
            validated_data=serializer.validated_data,
        )
        serializer.instance = address


class CustomerAddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CustomerAddressSerializer

    def get_queryset(self):
        return CustomerAddress.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        address = serializer.save()
        if address.is_default:
            set_default_address(
                user=self.request.user,
                address_id=address.pk,
            )


class SetDefaultAddressView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, address_id):
        address = set_default_address(
            user=request.user,
            address_id=address_id,
        )
        return Response({
            "message": "Default address updated.",
            "address": CustomerAddressSerializer(address).data,
        }, status=status.HTTP_200_OK)


# ---------------------------------------------------------
# WISHLIST
# ---------------------------------------------------------

class WishlistListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = WishlistItemSerializer

    def get_queryset(self):
        return WishlistItem.objects.filter(
            user=self.request.user,
            product__is_active=True,
        ).select_related("product")


WishlistItemListView = WishlistListView


class WishlistToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, product_id):
        product = get_object_or_404(
            Product,
            pk=product_id,
            is_active=True,
        )

        item, created = WishlistItem.objects.get_or_create(
            user=request.user,
            product=product,
        )

        if not created:
            item.delete()
            return Response({
                "saved": False,
                "message": "Product removed from wishlist.",
            })

        return Response(
            {
                "saved": True,
                "message": "Product added to wishlist.",
            },
            status=status.HTTP_201_CREATED,
        )


class WishlistRemoveView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        item = get_object_or_404(
            WishlistItem,
            pk=item_id,
            user=request.user,
        )
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------
# WISHLIST SHARING
# ---------------------------------------------------------

class GenerateWishlistShareView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile, _ = CustomerProfile.objects.get_or_create(
            user=request.user
        )

        share_id = (
            getattr(profile, "wishlist_share_token", None)
            or getattr(profile, "share_id", None)
        )

        if not share_id:
            share_id = uuid.uuid4()

            if hasattr(profile, "wishlist_share_token"):
                profile.wishlist_share_token = share_id
                profile.save(update_fields=["wishlist_share_token"])
            elif hasattr(profile, "share_id"):
                profile.share_id = share_id
                profile.save(update_fields=["share_id"])

        return Response(
            {
                "share_id": str(share_id),
                "share_path": f"/wishlist/shared/{share_id}/",
            },
            status=status.HTTP_200_OK,
        )


class PublicWishlistView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, share_id):
        if hasattr(CustomerProfile, "wishlist_share_token"):
            profile = (
                CustomerProfile.objects.filter(
                    wishlist_share_token=share_id
                )
                .select_related("user")
                .first()
            )
        elif hasattr(CustomerProfile, "share_id"):
            profile = (
                CustomerProfile.objects.filter(
                    share_id=share_id
                )
                .select_related("user")
                .first()
            )
        else:
            profile = None

        if not profile:
            return Response(
                {"detail": "Shared wishlist not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        items = WishlistItem.objects.filter(
            user=profile.user,
            product__is_active=True,
        ).select_related("product")

        serializer = WishlistItemSerializer(items, many=True)

        return Response(
            {
                "share_id": str(share_id),
                "items": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


# ---------------------------------------------------------
# ACCOUNT DELETION (NDPA COMPLIANCE)
# ---------------------------------------------------------

class CloseAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        
        # Option A: Soft Delete (Recommended for e-commerce)
        # We anonymize personal data but keep the order records for tax.
        
        user.is_active = False
        user.email = f"deleted_{user.pk}@luxelane.com"
        user.first_name = "Deleted"
        user.last_name = "User"
        user.phone_number = ""
        user.save()
        
        # Delete non-essential personal data
        user.saved_addresses.all().delete()
        user.wishlist_items.all().delete()

        return Response(
            {"message": "Your account has been closed and personal data anonymized."},
            status=status.HTTP_200_OK
        )