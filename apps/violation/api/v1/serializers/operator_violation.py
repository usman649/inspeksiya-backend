from rest_framework import serializers

from apps.authentication.models import User
from apps.object.api.v1.serializers import RegionSerializer
from apps.object.models import Facility
from apps.violation.models import OperatorViolation
from rest_framework.exceptions import ValidationError


class InspectorOperatorViolationShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "full_name")


class FacilityOperatorViolationShortSerializer(serializers.ModelSerializer):
    region = RegionSerializer()

    class Meta:
        model = Facility
        fields = (
            "id",
            "name",
            "object_name",
            "region",
        )


class OperatorViolationListSerializer(serializers.ModelSerializer):
    inspector = InspectorOperatorViolationShortSerializer(read_only=True)
    facility = FacilityOperatorViolationShortSerializer(read_only=True)

    class Meta:
        model = OperatorViolation
        fields = (
            "id",
            "inspector",
            "facility",
            "operator_violation_type",
            "operator_violation_status",
            "description",
            "files",
            'created_at'
        )


class OperatorViolationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperatorViolation
        fields = (
            "inspector",
            "facility",
            "operator_violation_type",
            "operator_violation_status",
            "description",
            "files",
        )


class OperatorViolationUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperatorViolation
        fields = ("operator_violation_status",)

    def validate(self, attrs):
        instance = getattr(self, "instance", None)
        if (
            instance
            and instance.operator_violation_status
            != OperatorViolation.OperatorViolationStatus.NEW
        ):
            raise ValidationError(
                {"message": "You can only update a violation with status NEW."}
            )
        return attrs


class FacilityShaffofShortSerializer(serializers.ModelSerializer):

    class Meta:
        model = Facility
        fields = (
            "id",
            "task_id",
            "shaffof_id",
        )


class InspectorShaffofShortSerializer(serializers.ModelSerializer):
    shaffof_id = serializers.IntegerField(
        source="user_additional_informations.shaffof_id"
    )

    class Meta:
        model = User
        fields = ("id", "shaffof_id", "full_name", "phone_number")


class OperatorViolationShaffofSerializer(serializers.ModelSerializer):
    facility = FacilityShaffofShortSerializer()
    inspector = InspectorShaffofShortSerializer()
    files = serializers.SerializerMethodField()

    class Meta:
        model = OperatorViolation
        fields = (
            "id",
            "facility",
            "inspector",
            "operator_violation_type",
            "operator_violation_status",
            "description",
            "files",
            "created_at",
        )

    def get_files(self, obj):
        if obj.files:
            return [obj.files.url]
        return []
