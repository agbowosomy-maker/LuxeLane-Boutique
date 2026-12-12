from rest_framework import serializers

from apps.consultations.models import (
    ConsultationSlot,
    ConsultationBooking,
)


class ConsultationSlotSerializer(serializers.ModelSerializer):

    remaining_capacity = serializers.IntegerField(read_only=True)

    class Meta:
        model = ConsultationSlot
        fields = [
            "id",
            "consultation_type",
            "starts_at",
            "ends_at",
            "capacity",
            "remaining_capacity",
        ]


class ConsultationBookingSerializer(serializers.ModelSerializer):

    slot_details = ConsultationSlotSerializer(
        source="slot",
        read_only=True,
    )

    class Meta:
        model = ConsultationBooking
        fields = [
            "id",
            "reference",
            "slot",
            "slot_details",
            "full_name",
            "email",
            "phone",
            "notes",
            "status",
            "cancellation_reason",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "reference",
            "status",
            "created_at",
        ]

    def validate_phone(self, value):
        value = value.strip()

        if len(value) < 7:
            raise serializers.ValidationError(
                "Enter a valid phone number."
            )

        return value


class ConsultationCancellationSerializer(serializers.Serializer):

    reason = serializers.CharField(
        max_length=250,
        required=False,
        allow_blank=True,
    )