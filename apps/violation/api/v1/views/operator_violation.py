from rest_framework.views import APIView

from apps.core.core import APIViewObject
from apps.core.permissions import IsOperatorPermission
from apps.core.swagger import auto_schema
from apps.violation.models import OperatorViolation
from apps.violation.api.v1.controllers.operator_violation import (
    OperatorViolationListController,
    OperatorViolationCreateController,
    OperatorViolationUpdateController,
    OperatorViolationReportPageController,
    OperatorViolationExcelReportPageController,
)
from drf_yasg import openapi


class OperatorViolationListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = OperatorViolation

    @auto_schema(
        controller_map={200: OperatorViolationListController},
        tags=["Operator-violations"],
        operation_description="Operator violation list",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Search by task_id",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="facility",
                in_=openapi.IN_QUERY,
                description="Filter by facility ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="operator_violation_type",
                in_=openapi.IN_QUERY,
                description="Filter by operator violation type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="operator_violation_status",
                in_=openapi.IN_QUERY,
                description="Filter by operator violation status",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Filter by region ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Archived operator violations",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return OperatorViolationListController(request=request).execute()


class OperatorViolationCreateAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = OperatorViolation

    @auto_schema(
        controller_map={200: OperatorViolationCreateController},
        tags=["Operator-violations"],
        operation_description="Operator violation create",
    )
    def post(self, request, *args, **kwargs):
        return OperatorViolationCreateController(request=request).execute()


class OperatorViolationUpdateAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = OperatorViolation
    lookup_field = "id"

    @auto_schema(
        controller_map={200: OperatorViolationUpdateController},
        tags=["Operator-violations"],
        operation_description="Operator violation update",
    )
    def patch(self, request, *args, **kwargs):
        return OperatorViolationUpdateController(
            request=request, operator_violation_obj=self.get_object()
        ).execute()


class OperatorViolationReportPageAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: OperatorViolationReportPageController},
        tags=["ReportPage"],
        operation_description="Operator violation report page",
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Get all cities according to region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="Get operator violations according to status or type",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return OperatorViolationReportPageController(request=request).execute()


class OperatorViolationExcelReportPageAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: OperatorViolationExcelReportPageController},
        tags=["ReportPage"],
        operation_description="Operator violation excel report page",
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Get all cities according to region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="Get operator violations according to status or type",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return OperatorViolationExcelReportPageController(request=request).execute()
