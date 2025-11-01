from rest_framework import serializers
from apps.device.models import Camera


class BaseCameraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camera
        fields = ("id", "name", "facility", "device_no")


class CameraCreateUpdateSerializer(BaseCameraSerializer):
    pass


class CameraResponseSerializer(BaseCameraSerializer):
    facility_name = serializers.CharField(
        source="facility.name", read_only=True, allow_null=True
    )

    class Meta(BaseCameraSerializer.Meta):
        model = BaseCameraSerializer.Meta.model
        fields = BaseCameraSerializer.Meta.fields + ("facility_name",)
