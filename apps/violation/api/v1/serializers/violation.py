from rest_framework import serializers
from apps.violation.models import Violation
from apps.object.api.v1.serializers.object import FacilityShortSerializer


class ViolationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Violation
        fields = ("id", "facility", "video")


class ViolationListSerializer(serializers.ModelSerializer):
    facility = FacilityShortSerializer(read_only=True)

    class Meta:
        model = Violation
        fields = ("id", "facility", "video")
