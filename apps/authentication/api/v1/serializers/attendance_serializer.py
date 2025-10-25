from datetime import time as dt_time
from django.utils import timezone
from rest_framework import serializers

from apps.authentication.models import Attendance, User


class AttendanceUserSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(
        source="additional_info.organization_name", read_only=True
    )

    class Meta:
        model = User
        fields = ("id", "full_name", "role", "organization_name")


class AttendanceSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(read_only=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = Attendance
        fields = ("id", "date", "created_at", "location_name", "status")

    def get_status(self, obj):
        if not getattr(obj, "created_at", None):
            return "absent"
        local_dt = timezone.localtime(obj.created_at)
        return "on_time" if local_dt.time() <= dt_time(9, 0, 59) else "late"
