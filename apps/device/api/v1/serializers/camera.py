from rest_framework import serializers
from apps.device.models import Camera, Image
from django.conf import settings
from apps.device.api.v1.business_logic.camera import CameraTokenBussinessLogic
from apps.core.exceptions import ValidationError


class BaseCameraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camera
        fields = (
            "id",
            "name",
            "facility",
            "device_no",
            "camera_type",
            "channel",
            "is_active",
        )


class CameraCreateUpdateSerializer(BaseCameraSerializer):
    verification_code = serializers.CharField(required=True)

    class Meta(BaseCameraSerializer.Meta):
        model = BaseCameraSerializer.Meta.model
        fields = BaseCameraSerializer.Meta.fields + ("verification_code",)

    def validate_device_no(self, value):
        camera = self.instance
        qs = Camera.objects.filter(device_no=value, is_active=True)
        if camera:
            qs = qs.exclude(id=camera.id)
        if qs.exists():
            raise ValidationError(
                message="Camera with this device number already exists",
                message_key="device_no",
            )
        return value


class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Image
        fields = ("id", "image", "camera", "created_at")


class CameraResponseSerializer(BaseCameraSerializer):
    facility_name = serializers.CharField(
        source="facility.name", read_only=True, allow_null=True
    )
    task_id = serializers.CharField(
        source="facility.task_id", read_only=True, allow_null=True
    )
    camera_stream_url = serializers.SerializerMethodField()
    camera_stream_token = serializers.SerializerMethodField()
    camera_images = ImageSerializer(many=True, read_only=True)

    class Meta(BaseCameraSerializer.Meta):
        model = BaseCameraSerializer.Meta.model
        fields = BaseCameraSerializer.Meta.fields + (
            "facility_name",
            "task_id",
            "verification_code",
            "camera_stream_url",
            "camera_stream_token",
            "camera_images",
        )

    def get_camera_stream_token(self, attr):
        return CameraTokenBussinessLogic.get_camera_token()

    def get_camera_stream_url(self, attr):
        return settings.CAMERA_BASE_URL
