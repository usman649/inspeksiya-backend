from rest_framework import status
from apps.core.controllers import BaseCRUDController, BaseController
from apps.core.utils import save_log, make_payload_values_for_update
from apps.core.models import Log
from apps.violation.api.v1.serializers.violation import (
    ViolationCreateSerializer,
    ViolationListSerializer,
    ViolationStatisticsSerializer,
    ViolationSerializer,
    ViolationUpdateSerializer,
    ViolationRegionCountListSerializer,
    ViolationTypeCountListSerializer,
    ViolationOperatorViolationCalendarSerializer,
    ViolationShaffofSerializer,
    ViolationReportPageSerializer,
)
from apps.violation.api.v1.serializers.operator_violation import (
    OperatorViolationShaffofSerializer,
)
from apps.violation.models import Violation, OperatorViolation
from django.db.models import Count, F, Case, When, IntegerField, Q
from urllib.request import Request
from apps.violation.api.v1.filters.violation_filter import (
    ViolationFilter,
    ViolationRegionFilter,
)
from apps.authentication.models import User
from apps.object.models import Region, City
from datetime import timedelta
from django.utils import timezone
from django.db.models.functions import Coalesce
from openpyxl import Workbook
from django.http import HttpResponse
from io import BytesIO


class ViolationStatisticsController(BaseController):
    response_serializer_class = ViolationStatisticsSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Violation.objects.count(), OperatorViolation.objects.count()
        return (
            Violation.objects.filter(inspector__region=user.region).count(),
            OperatorViolation.objects.filter(inspector__region=user.region).count(),
        )

    def _execute(self, *args, **kwargs):
        violations_quantity, operator_violations_quantity = self.get_queryset()
        return self.get_response_object(
            obj={
                "violations_quantity": violations_quantity
                + operator_violations_quantity
            },
            context={"request": self.request},
        )


class ViolationCreateListController(BaseCRUDController):
    response_serializer_class = ViolationListSerializer
    serializer_class = ViolationCreateSerializer

    def get_queryset(self):
        user = self.request.user
        is_archived = self.request.query_params.get("is_archived")

        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            queryset = Violation.objects.select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )
        else:
            queryset = Violation.objects.filter(
                facility__region=user.region
            ).select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )

        if is_archived in ["True", "true", "1"]:
            return queryset.filter(
                violation_status__in=[
                    Violation.ViolationStatus.VIOLATION,
                    Violation.ViolationStatus.CANCELED,
                    Violation.ViolationStatus.TECH_PROBLEM,
                ]
            )
        return queryset.filter(violation_status=Violation.ViolationStatus.NEW)

    def get(self, *args, **kwargs):
        filterset = ViolationFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(filterset, context={"request": self.request})

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        violation = serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.AI_VIOLATION,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            integration_name="AI server",
            payload={"data": new},
        )

        return self.get_response_object(
            violation,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class ViolationUpdateDetailController(BaseCRUDController):
    response_serializer_class = ViolationSerializer
    serializer_class = ViolationUpdateSerializer

    def __init__(self, request: Request, violation: Violation):
        super().__init__(request)
        self.violation = violation

    def patch(self, *args, **kwargs):
        old = self.serializer_class(self.violation).data
        data = self.request.data
        serializer = self.serializer_class(
            data=data,
            instance=self.violation,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.AI_VIOLATION,
            method=Log.Method.PATCH,
            action=Log.Action.UPDATE,
            user=self.request.user.id,
            payload={
                "id": self.violation.id,
                "violation_type": old.get('violation_type', ''),
                "values": make_payload_values_for_update(old=old, new=new),
            },
        )
        return self.get_response_object(
            self.violation, context={"request": self.request}
        )

    def get(self, *args, **kwargs):
        return self.get_response_object(
            self.violation, context={"request": self.request}
        )


class ViolationRegionCountListController(BaseController):
    response_serializer_class = ViolationRegionCountListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Violation.objects.select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )
        return Violation.objects.filter(facility__region=user.region).select_related(
            "facility",
            "inspector",
            "facility__city",
            "facility__city__region",
        )

    def get_queryset_regions(self):
        user = self.request.user
        regions = Region.objects.all()

        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            regions = regions.filter(id=user.region.id)
        return regions

    def _execute(self, *args, **kwargs):
        queryset = self.get_queryset()
        filterset = ViolationRegionFilter(self.request.query_params, queryset=queryset)
        violations = filterset.qs

        region_counts = violations.values(
            "facility__region__id",
            region=F("facility__region__name"),
        ).annotate(count=Count("id"))

        region_count_dict = {
            r["facility__region__id"]: r["count"] for r in region_counts
        }

        response = [
            {"region": region.name, "count": region_count_dict.get(region.id, 0)}
            for region in self.get_queryset_regions()
        ]

        return self.get_response(response, many=True, context={"request": self.request})


class ViolationTypeCountListController(BaseController):
    response_serializer_class = ViolationTypeCountListSerializer

    def _execute(self, *args, **kwargs):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            queryset = Violation.objects.select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )
        else:
            queryset = Violation.objects.filter(
                facility__region=user.region
            ).select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )
        response_data = queryset.aggregate(
            technical_safety=Count(
                Case(
                    When(
                        violation_type="technical_safety",
                        violation_status=Violation.ViolationStatus.NEW,
                        then=1,
                    ),
                    output_field=IntegerField(),
                )
            ),
            project_compliance=Count(
                Case(
                    When(
                        violation_type="project_compliance",
                        violation_status=Violation.ViolationStatus.NEW,
                        then=1,
                    ),
                    output_field=IntegerField(),
                )
            ),
            waste_presence=Count(
                Case(
                    When(
                        violation_type="waste_presence",
                        violation_status=Violation.ViolationStatus.NEW,
                        then=1,
                    ),
                    output_field=IntegerField(),
                )
            ),
            equipment_count=Count(
                Case(
                    When(
                        violation_type="equipment_count",
                        violation_status=Violation.ViolationStatus.NEW,
                        then=1,
                    ),
                    output_field=IntegerField(),
                )
            ),
            car_wash=Count(
                Case(
                    When(
                        violation_type="car_wash",
                        violation_status=Violation.ViolationStatus.NEW,
                        then=1,
                    ),
                    output_field=IntegerField(),
                )
            ),
            action_detected=Count(
                Case(
                    When(
                        violation_type="action_detected",
                        violation_status=Violation.ViolationStatus.NEW,
                        then=1,
                    ),
                    output_field=IntegerField(),
                )
            ),
        )
        return self.get_response_object(
            response_data, context={"request": self.request}
        )


class ViolationOperatorViolationCalendarController(BaseController):
    response_serializer_class = ViolationOperatorViolationCalendarSerializer

    def get_queryset(self):
        user = self.request.user
        three_days_ago = timezone.now() - timedelta(days=3)
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Violation.objects.filter(
                created_at__gte=three_days_ago
            ), OperatorViolation.objects.filter(created_at__gte=three_days_ago)
        return (
            Violation.objects.filter(
                inspector__region=user.region, created_at__gte=three_days_ago
            ),
            OperatorViolation.objects.filter(
                inspector__region=user.region, created_at__gte=three_days_ago
            ),
        )

    def _execute(self, *args, **kwargs):
        violations, operator_violations = self.get_queryset()

        data = {
            "violations": violations,
            "operator_violations": operator_violations,
        }

        return self.get_response_object(
            data,
            context={"request": self.request},
        )


class ViolationShaffofListController(BaseController):
    response_serializer_class = ViolationShaffofSerializer

    def get_queryset(self):
        violation_type = self.request.query_params.get("type")

        # 1-type is operator violations
        if violation_type in [1, "1"]:
            self.response_serializer_class = OperatorViolationShaffofSerializer
            return OperatorViolation.objects.all()

        # 2-type is ai violations
        elif violation_type in [2, "2"]:
            return Violation.objects.all()

        return []

    def _execute(self, *args, **kwargs):
        violations = self.get_queryset()
        return self.get_paginated_response(
            violations, context={"request": self.request}
        )


class ViolationReportPageController(BaseController):
    response_serializer_class = ViolationReportPageSerializer

    def get_city_statistics(self, region_id, user):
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
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.TECHNICAL_SAFETY
                        )
                    ),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.PROJECT_COMPLIANCE
                        )
                    ),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.WASTE_PRESENCE
                        )
                    ),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.EQUIPMENT_COUNT
                        )
                    ),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.CAR_WASH
                        )
                    ),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.ACTION_DETECTED
                        )
                    ),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_city__facility_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.NEW
                        )
                    ),
                ),
                0,
            ),
            violation=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.VIOLATION
                        )
                    ),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.CANCELED
                        )
                    ),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.TECH_PROBLEM
                        )
                    ),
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
            "violation",
            "canceled",
            "tech_problem",
        )

    def get_region_statistics(self, user):
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            queryset = Region.objects.all()
        else:
            queryset = Region.objects.filter(id=user.region_id)

        return queryset.annotate(
            facility__region__name=F("name"),
            facility__region__region_choices=F("region_choices"),
            technical_safety=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.TECHNICAL_SAFETY
                        )
                    ),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.PROJECT_COMPLIANCE
                        )
                    ),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.WASTE_PRESENCE
                        )
                    ),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.EQUIPMENT_COUNT
                        )
                    ),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.CAR_WASH
                        )
                    ),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.ACTION_DETECTED
                        )
                    ),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_region__facility_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.NEW
                        )
                    ),
                ),
                0,
            ),
            violation=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.VIOLATION
                        )
                    ),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.CANCELED
                        )
                    ),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.TECH_PROBLEM
                        )
                    ),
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
            "violation",
            "canceled",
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


class ViolationExcelReportPageController(BaseController):

    def get_city_statistics(self, region_id, user):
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
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.TECHNICAL_SAFETY
                        )
                    ),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.PROJECT_COMPLIANCE
                        )
                    ),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.WASTE_PRESENCE
                        )
                    ),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.EQUIPMENT_COUNT
                        )
                    ),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.CAR_WASH
                        )
                    ),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_type=(
                            Violation.ViolationType.ACTION_DETECTED
                        )
                    ),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_city__facility_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.NEW
                        )
                    ),
                ),
                0,
            ),
            violation=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.VIOLATION
                        )
                    ),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.CANCELED
                        )
                    ),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                    filter=Q(
                        facilities_city__facility_violation__violation_status=(
                            Violation.ViolationStatus.TECH_PROBLEM
                        )
                    ),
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
            "violation",
            "canceled",
            "tech_problem",
        )

    def get_region_statistics(self, user):
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            queryset = Region.objects.all()
        else:
            queryset = Region.objects.filter(id=user.region_id)

        return queryset.annotate(
            facility__region__name=F("name"),
            facility__region__region_choices=F("region_choices"),
            technical_safety=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.TECHNICAL_SAFETY
                        )
                    ),
                ),
                0,
            ),
            project_compliance=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.PROJECT_COMPLIANCE
                        )
                    ),
                ),
                0,
            ),
            waste_presence=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.WASTE_PRESENCE
                        )
                    ),
                ),
                0,
            ),
            equipment_count=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.EQUIPMENT_COUNT
                        )
                    ),
                ),
                0,
            ),
            car_wash=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.CAR_WASH
                        )
                    ),
                ),
                0,
            ),
            action_detected=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_type=(
                            Violation.ViolationType.ACTION_DETECTED
                        )
                    ),
                ),
                0,
            ),
            total=Coalesce(Count("facilities_region__facility_violation"), 0),
            new=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.NEW
                        )
                    ),
                ),
                0,
            ),
            violation=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.VIOLATION
                        )
                    ),
                ),
                0,
            ),
            canceled=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.CANCELED
                        )
                    ),
                ),
                0,
            ),
            tech_problem=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                    filter=Q(
                        facilities_region__facility_violation__violation_status=(
                            Violation.ViolationStatus.TECH_PROBLEM
                        )
                    ),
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
            "violation",
            "canceled",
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
                    "Violation",
                    "Canceled",
                    "Tech Problem",
                    "Total",
                ]
            )

            for item in violations:
                ws.append(
                    [
                        item.get("facility__region__name", "-"),
                        item.get("new", 0),
                        item.get("violation", 0),
                        item.get("canceled", 0),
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
            'attachment; filename="violations_report.xlsx"'
        )

        return response
