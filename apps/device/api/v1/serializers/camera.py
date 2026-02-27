from rest_framework import serializers
from apps.device.models import Camera, CameraVPNUrl, Image, CameraVPN, CameraVPNPeer, CameraVPNOperator
from apps.authentication.models import User
from apps.object.models import Facility, Region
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


class CameraVPNRegionShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ("id", "name", "region_choices")


class CameraVPNUserShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "full_name")


class CameraVPNFacilityShortSerializer(serializers.ModelSerializer):
    region = CameraVPNRegionShortSerializer()

    class Meta:
        model = Facility
        fields = ("id", "object_name", "name", "region")


class CameraVPNUrlListSerializer(serializers.ModelSerializer):
    class Meta:
        model = CameraVPNUrl
        fields = ("id", "camera_vpn", "url", "camera_vpn_type")


class CameraVPNUrlIntegrationSerializer(serializers.ModelSerializer):
    facility = serializers.IntegerField(source="camera_vpn.facility.id")
    class Meta:
        model = CameraVPNUrl
        fields = ("id", "camera_vpn", "url", "camera_vpn_type", "facility")

class CameraVPNUrlActiveSerializer(serializers.Serializer):
    online = serializers.IntegerField(required=False)
    offline = serializers.IntegerField(required=False)
    details = serializers.ListField(child=serializers.CharField())
    total = serializers.IntegerField(required=False)


class CameraVPNListSerializer(serializers.ModelSerializer):
    user = CameraVPNUserShortSerializer()
    facility = CameraVPNFacilityShortSerializer()

    class Meta:
        model = CameraVPN
        fields = ("id", "name", "user", "facility", "address")


class CameraVPNCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CameraVPN
        fields = (
            "id",
            "name",
            "facility",
        )


class CameraVPNSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    private_key = serializers.CharField()
    address = serializers.CharField()
    public_key = serializers.CharField()
    allowed_ip = serializers.CharField()
    endpoint = serializers.CharField()
    persistent_keep_alive = serializers.IntegerField()


class CameraVPNUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CameraVPN
        fields = ("id", "name", "facility")



class CameraVPNPeerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CameraVPNPeer
        fields = (
            "id",
            "publik_key",
            "allowed_ip",
            "endpoint",
            "persistent_keep_alive",
        )

class CameraVPNDetailSerializer(serializers.ModelSerializer):
    user = CameraVPNUserShortSerializer()
    facility = CameraVPNFacilityShortSerializer()
    camera_vpn_peer = CameraVPNPeerSerializer()
    camera_vpn_urls = CameraVPNUrlListSerializer(many=True)


    class Meta:
        model = CameraVPN
        fields = (
            "id",
            "name",
            "user",
            "facility",
            "is_active",
            "address",
            "private_key",
            "camera_vpn_peer",
            "camera_vpn_urls",
        )


class CameraVPNStatisticsAdditionalSerializer(serializers.Serializer):
    camera_vpn_type = serializers.CharField()
    count = serializers.IntegerField()


class CameraVPNStatisticsSerializer(serializers.Serializer):
    camera_vpn_total = serializers.IntegerField()
    data = CameraVPNStatisticsAdditionalSerializer(many=True)


class CameraAndCameraVPNStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()


class CameraVPNOperatorCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CameraVPNOperator
        fields = ("user",)