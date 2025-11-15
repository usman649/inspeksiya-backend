from rest_framework import serializers

from apps.authentication.api.v1.serializers.user import UserGetSerializer
from apps.object.api.v1.serializers.object import FacilityDetailSerializer
from apps.violation.models import OperatorViolation


class OperatorViolationListSerializer(serializers.ModelSerializer):
    inspector = UserGetSerializer(read_only=True)
    facility = FacilityDetailSerializer(read_only=True)

    class Meta:
        model = OperatorViolation
        fields = (
            "id",
            "inspector",
            "facility",
            "operator_violation_type",
            "description",
            "files",
        )


class OperatorViolationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperatorViolation
        fields = (
            "inspector",
            "facility",
            "operator_violation_type",
            "description",
            "files",
        )
