from apps.core.controllers import BaseController, BaseCRUDController
from apps.authentication.models import User
from apps.object.models import Region, City
from apps.violation.models import OperatorViolation
from apps.violation.api.v1.serializers.operator_violation import (
    OperatorViolationListSerializer,
    OperatorViolationCreateSerializer,
    OperatorViolationUpdateSerializer,
    OperatorViolationReportPageSerializer,
)
from apps.violation.api.v1.filters.operator_violation_filter import (
    OperatorViolationFilter,
)

from rest_framework import status
from urllib.request import Request
from django.db.models import Q, Count, F
from django.db.models.functions import Coalesce
from openpyxl import Workbook
from django.http import HttpResponse
from io import BytesIO
from apps.core.utils import save_log, make_payload_values_for_update
from apps.core.models import Log


class OperatorViolationListController(BaseController):
    response_serializer_class = OperatorViolationListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return OperatorViolation.objects.select_related(
                "inspector",
                "facility",
            )
        return OperatorViolation.objects.filter(
            facility__region=user.region
        ).select_related(
            "inspector",
            "facility",
        )

    def _execute(self, *args, **kwargs):
        operator_violations = OperatorViolationFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(
            operator_violations, context={"request": self.request}
        )


class OperatorViolationCreateController(BaseController):
    serializer_class = OperatorViolationCreateSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.OPERATOR_VIOLATION,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            user=self.request.user.id,
            payload={"data": new},
        )
        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class OperatorViolationUpdateController(BaseCRUDController):
    response_serializer_class = OperatorViolationListSerializer
    serializer_class = OperatorViolationUpdateSerializer

    def __init__(self, request: Request, operator_violation_obj: OperatorViolation):
        super().__init__(request)
        self.operator_violation_obj = operator_violation_obj

    def _execute(self, *args, **kwargs):
        old = self.serializer_class(self.operator_violation_obj).data
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.operator_violation_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        update_operator_violation = serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.OPERATOR_VIOLATION,
            method=Log.Method.PATCH,
            action=Log.Action.UPDATE,
            user=self.request.user.id,
            payload={
                "id": self.operator_violation_obj.id,
                "values": make_payload_values_for_update(old=old, new=new),
            },
        )

        return self.get_response_object(
            update_operator_violation,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )


class OperatorViolationReportPageController(BaseController):
    response_serializer_class = OperatorViolationReportPageSerializer

    def get_city_statistics(self, region_id, user):
        CITY_VIOLATION_PATH = (
            "facilities_city__facility_operator_violation__operator_violation_type"
        )
        TECH_SAFETY = OperatorViolation.OperatorViolationType.TECHNICAL_SAFETY
        PROJECT_COMPLIANCE = OperatorViolation.OperatorViolationType.PROJECT_COMPLIANCE
        WASTE_PRESENCE = OperatorViolation.OperatorViolationType.WASTE_PRESENCE
        EQUIPMENT_COUNT = OperatorViolation.OperatorViolationType.EQUIPMENT_COUNT
        CAR_WASH = OperatorViolation.OperatorViolationType.CAR_WASH
        ACTION_DETECTED = OperatorViolation.OperatorViolationType.ACTION_DETECTED

        CITY_VIOLATION_STATUS_PATH = (
            "facilities_city__facility_operator_violation__operator_violation_status"
        )
        NEW = OperatorViolation.OperatorViolationStatus.NEW
        IN_PROCESS = OperatorViolation.OperatorViolationStatus.IN_PROCESS
        CANCELED = OperatorViolation.OperatorViolationStatus.CANCELED
        RESOLVED = OperatorViolation.OperatorViolationStatus.RESOLVED
        TECH_PROBLEM = OperatorViolation.OperatorViolationStatus.TECH_PROBLEM

        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(user.region_id) != str(region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)

        return queryset.annotate(
            facility__region__name=F("name"),
            facility__region__region_choices=F("region__region_choices"),
            technical_safety=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: TECH_SAFETY}),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: PROJECT_COMPLIANCE}),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: WASTE_PRESENCE}),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: EQUIPMENT_COUNT}),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: CAR_WASH}),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: ACTION_DETECTED}),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_city__facility_operator_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: NEW}),
                ),
                0,
            ),
            in_process=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: IN_PROCESS}),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: CANCELED}),
                ),
                0,
            ),
            resolved=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: RESOLVED}),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: TECH_PROBLEM}),
                ),
                0,
            ),
        ).values(
            "facility__region__name",
            "facility__region__region_choices",
            "technical_safety",
            "project_compliance",
            "waste_presence",
            "equipment_count",
            "car_wash",
            "action_detected",
            "total",
            "new",
            "in_process",
            "canceled",
            "resolved",
            "tech_problem",
        )

    def get_region_statistics(self, user):
        REGION_VIOLATION_PATH = (
            "facilities_region__facility_operator_violation__operator_violation_type"
        )
        TECH_SAFETY = OperatorViolation.OperatorViolationType.TECHNICAL_SAFETY
        PROJECT_COMPLIANCE = OperatorViolation.OperatorViolationType.PROJECT_COMPLIANCE
        WASTE_PRESENCE = OperatorViolation.OperatorViolationType.WASTE_PRESENCE
        EQUIPMENT_COUNT = OperatorViolation.OperatorViolationType.EQUIPMENT_COUNT
        CAR_WASH = OperatorViolation.OperatorViolationType.CAR_WASH
        ACTION_DETECTED = OperatorViolation.OperatorViolationType.ACTION_DETECTED

        REGION_VIOLATION_STATUS_PATH = (
            "facilities_region__facility_operator_violation__operator_violation_status"
        )
        NEW = OperatorViolation.OperatorViolationStatus.NEW
        IN_PROCESS = OperatorViolation.OperatorViolationStatus.IN_PROCESS
        CANCELED = OperatorViolation.OperatorViolationStatus.CANCELED
        RESOLVED = OperatorViolation.OperatorViolationStatus.RESOLVED
        TECH_PROBLEM = OperatorViolation.OperatorViolationStatus.TECH_PROBLEM

        queryset = (
            Region.objects.all()
            if user.role
            in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]
            else Region.objects.filter(id=user.region_id)
        )

        return queryset.annotate(
            facility__region__name=F("name"),
            facility__region__region_choices=F("region_choices"),
            technical_safety=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: TECH_SAFETY}),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: PROJECT_COMPLIANCE}),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: WASTE_PRESENCE}),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: EQUIPMENT_COUNT}),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: CAR_WASH}),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: ACTION_DETECTED}),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_region__facility_operator_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: NEW}),
                ),
                0,
            ),
            in_process=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: IN_PROCESS}),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: CANCELED}),
                ),
                0,
            ),
            resolved=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: RESOLVED}),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: TECH_PROBLEM}),
                ),
                0,
            ),
        ).values(
            "facility__region__name",
            "facility__region__region_choices",
            "technical_safety",
            "project_compliance",
            "waste_presence",
            "equipment_count",
            "car_wash",
            "action_detected",
            "total",
            "new",
            "in_process",
            "canceled",
            "resolved",
            "tech_problem",
        )

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")

        if region_id:
            return self.get_city_statistics(region_id, user)

        return self.get_region_statistics(user)

    def _execute(self, *args, **kwargs):
        violations = self.get_queryset()
        return self.get_response(
            violations, many=True, context={"request": self.request}
        )


class OperatorViolationExcelReportPageController(BaseController):

    def get_city_statistics(self, region_id, user):
        CITY_VIOLATION_PATH = (
            "facilities_city__facility_operator_violation__operator_violation_type"
        )
        TECH_SAFETY = OperatorViolation.OperatorViolationType.TECHNICAL_SAFETY
        PROJECT_COMPLIANCE = OperatorViolation.OperatorViolationType.PROJECT_COMPLIANCE
        WASTE_PRESENCE = OperatorViolation.OperatorViolationType.WASTE_PRESENCE
        EQUIPMENT_COUNT = OperatorViolation.OperatorViolationType.EQUIPMENT_COUNT
        CAR_WASH = OperatorViolation.OperatorViolationType.CAR_WASH
        ACTION_DETECTED = OperatorViolation.OperatorViolationType.ACTION_DETECTED

        CITY_VIOLATION_STATUS_PATH = (
            "facilities_city__facility_operator_violation__operator_violation_status"
        )
        NEW = OperatorViolation.OperatorViolationStatus.NEW
        IN_PROCESS = OperatorViolation.OperatorViolationStatus.IN_PROCESS
        CANCELED = OperatorViolation.OperatorViolationStatus.CANCELED
        RESOLVED = OperatorViolation.OperatorViolationStatus.RESOLVED
        TECH_PROBLEM = OperatorViolation.OperatorViolationStatus.TECH_PROBLEM

        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(user.region_id) != str(region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)

        return queryset.annotate(
            facility__region__name=F("name"),
            facility__region__region_choices=F("region__region_choices"),
            technical_safety=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: TECH_SAFETY}),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: PROJECT_COMPLIANCE}),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: WASTE_PRESENCE}),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: EQUIPMENT_COUNT}),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: CAR_WASH}),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_PATH: ACTION_DETECTED}),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_city__facility_operator_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: NEW}),
                ),
                0,
            ),
            in_process=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: IN_PROCESS}),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: CANCELED}),
                ),
                0,
            ),
            resolved=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: RESOLVED}),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                    filter=Q(**{CITY_VIOLATION_STATUS_PATH: TECH_PROBLEM}),
                ),
                0,
            ),
        ).values(
            "facility__region__name",
            "facility__region__region_choices",
            "technical_safety",
            "project_compliance",
            "waste_presence",
            "equipment_count",
            "car_wash",
            "action_detected",
            "total",
            "new",
            "in_process",
            "canceled",
            "resolved",
            "tech_problem",
        )

    def get_region_statistics(self, user):
        REGION_VIOLATION_PATH = (
            "facilities_region__facility_operator_violation__operator_violation_type"
        )
        TECH_SAFETY = OperatorViolation.OperatorViolationType.TECHNICAL_SAFETY
        PROJECT_COMPLIANCE = OperatorViolation.OperatorViolationType.PROJECT_COMPLIANCE
        WASTE_PRESENCE = OperatorViolation.OperatorViolationType.WASTE_PRESENCE
        EQUIPMENT_COUNT = OperatorViolation.OperatorViolationType.EQUIPMENT_COUNT
        CAR_WASH = OperatorViolation.OperatorViolationType.CAR_WASH
        ACTION_DETECTED = OperatorViolation.OperatorViolationType.ACTION_DETECTED

        REGION_VIOLATION_STATUS_PATH = (
            "facilities_region__facility_operator_violation__operator_violation_status"
        )
        NEW = OperatorViolation.OperatorViolationStatus.NEW
        IN_PROCESS = OperatorViolation.OperatorViolationStatus.IN_PROCESS
        CANCELED = OperatorViolation.OperatorViolationStatus.CANCELED
        RESOLVED = OperatorViolation.OperatorViolationStatus.RESOLVED
        TECH_PROBLEM = OperatorViolation.OperatorViolationStatus.TECH_PROBLEM

        queryset = (
            Region.objects.all()
            if user.role
            in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]
            else Region.objects.filter(id=user.region_id)
        )

        return queryset.annotate(
            facility__region__name=F("name"),
            facility__region__region_choices=F("region_choices"),
            technical_safety=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: TECH_SAFETY}),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: PROJECT_COMPLIANCE}),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: WASTE_PRESENCE}),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: EQUIPMENT_COUNT}),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: CAR_WASH}),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_PATH: ACTION_DETECTED}),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_region__facility_operator_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: NEW}),
                ),
                0,
            ),
            in_process=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: IN_PROCESS}),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: CANCELED}),
                ),
                0,
            ),
            resolved=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: RESOLVED}),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                    filter=Q(**{REGION_VIOLATION_STATUS_PATH: TECH_PROBLEM}),
                ),
                0,
            ),
        ).values(
            "facility__region__name",
            "facility__region__region_choices",
            "technical_safety",
            "project_compliance",
            "waste_presence",
            "equipment_count",
            "car_wash",
            "action_detected",
            "total",
            "new",
            "in_process",
            "canceled",
            "resolved",
            "tech_problem",
        )

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")

        if region_id:
            return self.get_city_statistics(region_id, user)

        return self.get_region_statistics(user)

    def _execute(self, *args, **kwargs):
        violations = self.get_queryset()
        type_param = self.request.query_params.get("type", "status")

        wb = Workbook()
        ws = wb.active
        ws.title = "Operator Violations Report"

        if type_param == "type":
            ws.append(
                [
                    "Name",
                    "Technical Safety",
                    "Project Compliance",
                    "Waste Presence",
                    "Equipment Count",
                    "Car Wash",
                    "Action Detected",
                    "Total",
                ]
            )

            for item in violations:
                ws.append(
                    [
                        item.get("facility__region__name", "-"),
                        item.get("technical_safety", 0),
                        item.get("project_compliance", 0),
                        item.get("waste_presence", 0),
                        item.get("equipment_count", 0),
                        item.get("car_wash", 0),
                        item.get("action_detected", 0),
                        item.get("total", 0),
                    ]
                )
        else:
            ws.append(
                [
                    "Name",
                    "New",
                    "In Process",
                    "Canceled",
                    "Resolved",
                    "Tech Problem",
                    "Total",
                ]
            )

            for item in violations:
                ws.append(
                    [
                        item.get("facility__region__name", "-"),
                        item.get("new", 0),
                        item.get("in_process", 0),
                        item.get("canceled", 0),
                        item.get("resolved", 0),
                        item.get("tech_problem", 0),
                        item.get("total", 0),
                    ]
                )

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = (
            'attachment; filename="operator_violations_report.xlsx"'
        )

        return response
