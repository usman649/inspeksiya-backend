from apps.authentication.models import User
from apps.core.models import Log
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    region_choices = serializers.CharField(
        source="region.region_choices", read_only=True
    )

    class Meta:
        model = User
        fields = ("id", "full_name", "role", "region_choices")


class LogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Log
        fields = (
            "id",
            "user",
            "log_type",
            "method",
            "action",
            "integration_name",
            "payload",
            "created_at",
        )


class LogListSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Log
        fields = (
            "id",
            "user",
            "log_type",
            "method",
            "action",
            "integration_name",
            "payload",
            "created_at",
        )
