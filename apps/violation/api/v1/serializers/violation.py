from rest_framework import serializers

from apps.object.models import Facility
from apps.violation.api.v1.serializers.operator_violation import (
    OperatorViolationListSerializer,
)
from apps.violation.models import Violation
from apps.authentication.models import User


class ViolationUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Violation
        fields = ("id", "violation_type", "description", "violation_status")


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
            "violation_status",
        )


class ViolationStatisticsSerializer(serializers.Serializer):
    violations_quantity = serializers.IntegerField()


class ViolationCreateSerializer(serializers.ModelSerializer):
    violation_ai_data = serializers.JSONField(default=[])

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
            "violation_ai_data",
        )


class InspectorViolationShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "full_name")


class FacilityViolationShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Facility
        fields = (
            "id",
            "name",
            "object_name",
            "task_id",
        )


class ViolationListSerializer(serializers.ModelSerializer):
    facility = FacilityViolationShortSerializer(read_only=True)
    inspector = serializers.SerializerMethodField()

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
            "violation_status",
            "violation_ai_data",
            "created_at",
        )

    def get_inspector(self, obj):
        if obj.facility and obj.facility.inspector:
            return InspectorViolationShortSerializer(obj.facility.inspector).data
        return None


class ViolationRegionCountListSerializer(serializers.Serializer):
    region = serializers.CharField()
    count = serializers.IntegerField()


class ViolationTypeCountListSerializer(serializers.Serializer):
    technical_safety = serializers.IntegerField(default=0)
    project_compliance = serializers.IntegerField(default=0)
    waste_presence = serializers.IntegerField(default=0)
    equipment_count = serializers.IntegerField(default=0)
    car_wash = serializers.IntegerField(default=0)
    action_detected = serializers.IntegerField(default=0)

class ViolationSecondListSerializer(serializers.ModelSerializer):
    facility = FacilityViolationShortSerializer(read_only=True)
    inspector = serializers.SerializerMethodField()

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
            "violation_status",
            "created_at",
        )

    def get_inspector(self, obj):
        if obj.facility and obj.facility.inspector:
            return InspectorViolationShortSerializer(obj.facility.inspector).data
        return None

class ViolationOperatorViolationCalendarSerializer(serializers.Serializer):
    violations = ViolationSecondListSerializer(many=True)
    operator_violations = OperatorViolationListSerializer(many=True)


class FacilityShaffofShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Facility
        fields = (
            "id",
            "shaffof_id",
            "task_id",
        )


class InspectorShaffofShortSerializer(serializers.ModelSerializer):
    shaffof_id = serializers.IntegerField(
        source="user_additional_informations.shaffof_id"
    )

    class Meta:
        model = User
        fields = ("id", "shaffof_id", "full_name", "phone_number")


class ViolationShaffofSerializer(serializers.ModelSerializer):
    facility = FacilityShaffofShortSerializer(read_only=True)
    inspector = InspectorShaffofShortSerializer(read_only=True)
    files = serializers.SerializerMethodField()

    class Meta:
        model = Violation
        fields = (
            "id",
            "facility",
            "inspector",
            "files",
            "description",
            "violation_type",
            "violation_status",
            "created_at",
        )

    def get_files(self, obj):
        files = []

        if obj.video:
            files.append(obj.video.url)

        if obj.image:
            files.append(obj.image.url)

        return files


class ViolationReportPageSerializer(serializers.Serializer):
    name = serializers.CharField(source="facility__region__name")
    region_choices = serializers.CharField(source="facility__region__region_choices")

    technical_safety = serializers.IntegerField()
    project_compliance = serializers.IntegerField()
    waste_presence = serializers.IntegerField()
    equipment_count = serializers.IntegerField()
    car_wash = serializers.IntegerField()
    action_detected = serializers.IntegerField()
    total = serializers.IntegerField()

    new = serializers.IntegerField()
    violation = serializers.IntegerField()
    canceled = serializers.IntegerField()
    tech_problem = serializers.IntegerField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        type_param = request.query_params.get("type", "status") if request else "status"
        if type_param == "type":
            fields_to_remove = [
                "new",
                "violation",
                "canceled",
                "tech_problem",
            ]
        else:
            fields_to_remove = [
                "technical_safety",
                "project_compliance",
                "waste_presence",
                "equipment_count",
                "car_wash",
                "action_detected",
            ]

        for field_name in fields_to_remove:
            self.fields.pop(field_name)
