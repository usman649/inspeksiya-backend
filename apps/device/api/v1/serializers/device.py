from rest_framework import serializers
from apps.device.models import BodyCamera
from apps.authentication.models import User


class BodyCameraParamSerializer(serializers.Serializer):
    status = serializers.IntegerField(min_value=0, max_value=1, required=False)


class CameraQuantitySerializer(serializers.Serializer):
    camera_quantity = serializers.IntegerField()
    ptz_quantity = serializers.IntegerField()
    ip_quantity = serializers.IntegerField()
    private_quantity = serializers.IntegerField()
    government_quantity = serializers.IntegerField()


class BodyCameraQuantitySerializer(serializers.Serializer):
    body_camera_quantity = serializers.IntegerField()
    online_devices = serializers.IntegerField()


class BodyCameraTrackingParamsSerializer(serializers.Serializer):
    device_no = serializers.CharField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()


class BodyCameraTrackingSerializer(serializers.Serializer):
    device_no = serializers.CharField(source="id")
    latitude = serializers.CharField(source="mlat")
    longitude = serializers.CharField(source="mlng")
    gps_last_upload = serializers.CharField(source="gt")
    owner_name = serializers.CharField(source="abbr")
    speed = serializers.SerializerMethodField()

    def get_speed(self, obj):
        sp = obj.get("sp") or 0
        return int(sp / 10)


class BodyCameraStreamSerializer(serializers.Serializer):
    request_type = serializers.IntegerField()
    channel_number = serializers.IntegerField()
    bitstream_type = serializers.IntegerField()
    jsession = serializers.CharField()
    base_url = serializers.CharField()


class BodyCameraShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = BodyCamera
        fields = ("id", "inspector", "device_no", "body_camera_type", "given_at")


class InspectorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "region", "full_name", "phone_number", "is_active")


class BodyCameraSerializer(serializers.ModelSerializer):
    device_no = serializers.CharField(source="di")
    latitude = serializers.CharField(source="mlat")
    longitude = serializers.CharField(source="mlng")
    owner_name = serializers.CharField(source="abbr")
    inspector = serializers.JSONField(read_only=True)
    inspector_fullname = serializers.CharField(
        source="inspector.full_name", read_only=True
    )
    speed = serializers.SerializerMethodField()
    is_online = serializers.BooleanField(source="ol")

    class Meta:
        model = BodyCamera
        fields = (
            "id",
            "inspector",
            "inspector_fullname",
            "device_no",
            "latitude",
            "longitude",
            "owner_name",
            "speed",
            "is_online",
            "given_at",
            "body_camera_type",
        )

    def get_speed(self, obj):
        sp = obj.get("sp") or 0
        return int(sp / 10)


class BodyCameraCreateUpdateSerializer(serializers.Serializer):
    inspector = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.UserRoles.INSPECTOR)
    )
    device_no = serializers.IntegerField()
    body_camera_type = serializers.ChoiceField(
        choices=BodyCamera.BodyCameraType.choices,
        default=BodyCamera.BodyCameraType.BC01,
    )
    given_at = serializers.DateField()


class BodyCameraListSerializer(serializers.ModelSerializer):
    class Meta:
        model = BodyCamera
        fields = (
            "id",
            "inspector",
            "device_no",
            "given_at",
            "body_camera_type",
        )
