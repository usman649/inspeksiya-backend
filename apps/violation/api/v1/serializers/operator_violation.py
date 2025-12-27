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
            "created_at",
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


class OperatorViolationReportPageSerializer(serializers.Serializer):
    name = serializers.CharField(source="facility__region__name")
    region_choices = serializers.CharField(source="facility__region__region_choices")

    technical_safety = serializers.IntegerField()
    project_compliance = serializers.IntegerField()
    waste_presence = serializers.IntegerField()
    equipment_count = serializers.IntegerField()
    car_wash = serializers.IntegerField()
    action_detected = serializers.IntegerField()
    total_types = serializers.IntegerField()

    new = serializers.IntegerField()
    in_process = serializers.IntegerField()
    canceled = serializers.IntegerField()
    resolved = serializers.IntegerField()
    tech_problem = serializers.IntegerField()
    total_statuses = serializers.IntegerField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        type_param = request.query_params.get("type", "status") if request else "status"
        if type_param == "type":
            fields_to_remove = [
                "new",
                "in_process",
                "canceled",
                "resolved",
                "tech_problem",
                "total_statuses",
            ]
        else:
            fields_to_remove = [
                "technical_safety",
                "project_compliance",
                "waste_presence",
                "equipment_count",
                "car_wash",
                "action_detected",
                "total_types",
            ]

        for field_name in fields_to_remove:
            self.fields.pop(field_name)
