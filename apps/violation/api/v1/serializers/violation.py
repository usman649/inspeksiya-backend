from rest_framework import serializers
from apps.violation.models import Violation
from apps.object.api.v1.serializers.object import FacilityShortSerializer
from apps.authentication.api.v1.serializers.user import UserGetSerializer


class ViolationUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Violation
        fields = ("id", "violation_type", "description")


class ViolationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Violation
        fields = (
            "id",
            "facility",
            "inspector",
            "video",
            "image",
            "description",
            "violation_type",
        )


class ViolationStatisticsSerializer(serializers.Serializer):
    violations_quantity = serializers.IntegerField()


class ViolationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Violation
        fields = ("id", "facility", "inspector", "video", "image")


class ViolationListSerializer(serializers.ModelSerializer):
    facility = FacilityShortSerializer(read_only=True)
    inspector = UserGetSerializer(read_only=True)

    class Meta:
        model = Violation
        fields = (
            "id",
            "facility",
            "inspector",
            "video",
            "image",
            "description",
            "violation_type",
            "created_at",
        )


class ViolationRegionCountListSerializer(serializers.Serializer):
    region = serializers.CharField()
    total = serializers.IntegerField()

    def to_representation(self, instance):
        return {instance["region"]: instance["total"]}
