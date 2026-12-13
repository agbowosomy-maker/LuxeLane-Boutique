
from django.contrib.auth import get_user_model
from django.db import transaction
from django.contrib.auth.password_validation import validate_password
from django.conf import settings

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.loyalty.models import LoyaltyAccount
from apps.accounts.models import (
    CustomerProfile,
    CustomerAddress,
    WishlistItem,
)
from apps.core.services.email_service import (
    queue_email,
    send_queued_email,
)

User = get_user_model()


# ---------------------------------------------------------
# USER SERIALIZER
# ---------------------------------------------------------

class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "role",
            "date_joined",
        ]
        read_only_fields = [
            "id",
            "email",
            "role",
            "date_joined",
        ]


# ---------------------------------------------------------
# REGISTRATION SERIALIZER
# ---------------------------------------------------------

class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )

    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "password",
            "password_confirm",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({
                "password_confirm": "The passwords do not match."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            role=User.Role.CUSTOMER,
            **validated_data,
        )

        LoyaltyAccount.objects.get_or_create(user=user)
        CustomerProfile.objects.get_or_create(user=user)

        first_name = user.first_name or "there"

        email_record = queue_email(
            recipient=user.email,
            subject="Welcome to LuxeLane Boutique",
            template_name="welcome",
            context={
                "first_name": first_name,
                "shop_url": f"{settings.FRONTEND_URL}/shop",
            },
            idempotency_key=f"welcome:{user.pk}",
        )

        send_queued_email(email_record.pk)

        return user


# ---------------------------------------------------------
# LOGIN / JWT SERIALIZER
# ---------------------------------------------------------

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["email"] = user.email
        token["role"] = user.role

        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        data["user"] = UserSerializer(self.user).data

        return data


# ---------------------------------------------------------
# CUSTOMER PROFILE SERIALIZER
# ---------------------------------------------------------

class CustomerProfileSerializer(serializers.ModelSerializer):

    first_name = serializers.CharField(
        source="user.first_name",
        required=False,
        allow_blank=True,
    )

    last_name = serializers.CharField(
        source="user.last_name",
        required=False,
        allow_blank=True,
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True,
    )

    # Explicit list fields allow preference arrays to be submitted
    # through JSON and multipart form requests.

    preferred_categories = serializers.ListField(
        child=serializers.CharField(
            allow_blank=False,
            trim_whitespace=True,
        ),
        required=False,
        allow_empty=True,
    )

    preferred_sizes = serializers.ListField(
        child=serializers.CharField(
            allow_blank=False,
            trim_whitespace=True,
        ),
        required=False,
        allow_empty=True,
    )

    preferred_colours = serializers.ListField(
        child=serializers.CharField(
            allow_blank=False,
            trim_whitespace=True,
        ),
        required=False,
        allow_empty=True,
    )

    beauty_preferences = serializers.ListField(
        child=serializers.CharField(
            allow_blank=False,
            trim_whitespace=True,
        ),
        required=False,
        allow_empty=True,
    )

    class Meta:
        model = CustomerProfile

        fields = [
            "first_name",
            "last_name",
            "email",
            "preferred_categories",
            "preferred_sizes",
            "preferred_colours",
            "beauty_preferences",
            "updated_at",
        ]

        read_only_fields = [
            "email",
            "updated_at",
        ]

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})

        if user_data:
            user = instance.user

            if "first_name" in user_data:
                user.first_name = user_data["first_name"]

            if "last_name" in user_data:
                user.last_name = user_data["last_name"]

            user.save(
                update_fields=["first_name", "last_name"]
            )

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        return instance


# ---------------------------------------------------------
# CUSTOMER ADDRESS SERIALIZER
# ---------------------------------------------------------

class CustomerAddressSerializer(serializers.ModelSerializer):

    class Meta:
        model = CustomerAddress

        fields = [
            "id",
            "address_type",
            "state",
            "city",
            "street_address",
            "landmark",
            "is_default",
        ]

        read_only_fields = ["id"]


# ---------------------------------------------------------
# WISHLIST SERIALIZER
# ---------------------------------------------------------

class WishlistItemSerializer(serializers.ModelSerializer):

    product = serializers.SerializerMethodField()

    class Meta:
        model = WishlistItem

        fields = [
            "id",
            "product",
            "created_at",
        ]

        read_only_fields = fields

    def get_product(self, obj):
        from apps.catalog.serializers import ProductListSerializer

        return ProductListSerializer(
            obj.product,
            context=self.context,
        ).data
