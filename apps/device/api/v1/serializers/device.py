from rest_framework import serializers
from apps.authentication.api.v1.serializers.user import UserGetSerializer
from apps.device.models import BodyCamera

class BodyCameraSerializer(serializers.ModelSerializer):
    device_no = serializers.CharField(source="vi")
    latitude = serializers.CharField(source="mlat")
    longitude = serializers.CharField(source="mlng")
    owner_name = serializers.CharField(source="abbr")
    inspector_fullname = serializers.CharField(source="inspector.full_name", read_only=True)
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
            "is_online"
        )
    
    def get_speed(self, obj):
        sp = obj.get("sp")  or 0
        return int(sp/10)

        

class BodyCameraCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BodyCamera
        fields = (
            "id",
            "inspector",
            "device_no"
        )
