
from rest_framework import serializers


class RecoveryTokenSerializer(serializers.Serializer):
    token = serializers.UUIDField()
