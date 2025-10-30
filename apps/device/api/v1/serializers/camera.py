from rest_framework import serializers
from apps.device.models import Camera


class BaseCameraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camera
        fields = ("id", "name", "facility", "device_no")


class CameraCreateUpdateSerializer(BaseCameraSerializer):
    pass


class CameraResponseSerializer(BaseCameraSerializer):
    pass
