from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.core.core import APIViewObject
from apps.violation.models import Violation
from apps.violation.api.v1.controllers.violation import (
    ViolationCreateListController,
    ViolationStatisticsController,
    ViolationUpdateDetailController,
    ViolationRegionCountListController,
    ViolationTypeCountListController,
    ViolationOperatorViolationCalendarController,
    ViolationShaffofListController,
    ViolationReportPageController,
    ViolationExcelReportPageController,
)
from drf_yasg import openapi
from apps.core.permissions import IsOperatorPermission
from rest_framework.authentication import TokenAuthentication


class ViolationUpdateDetailAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = Violation
    lookup_field = "id"

    @auto_schema(
        controller_map={200: ViolationUpdateDetailController},
        tags=["Violation"],
        operation_description="Violation update",
    )
    def patch(self, request, *args, **kwargs):
        return ViolationUpdateDetailController(
            request=request, violation=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: ViolationUpdateDetailController},
        tags=["Violation"],
        operation_description="Violation update",
    )
    def get(self, request, *args, **kwargs):
        return ViolationUpdateDetailController(
            request=request, violation=self.get_object()
        ).execute()


class ViolationStatisticsAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={201: ViolationStatisticsController},
        tags=["Statistics"],
        operation_description="Create violation",
    )
    def get(self, request, *args, **kwargs):
        return ViolationStatisticsController(request=request).execute()


class ViolationCreateListAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={201: ViolationCreateListController},
        tags=["Violation"],
        operation_description="Create violation",
    )
    def post(self, request, *args, **kwargs):
        return ViolationCreateListController(request=request).execute()

    @auto_schema(
        controller_map={200: ViolationCreateListController},
        tags=["Violation"],
        operation_description="List of violations",
        manual_parameters=[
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
                name="violation_type",
                in_=openapi.IN_QUERY,
                description="Filter by violation type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="violation_status",
                in_=openapi.IN_QUERY,
                description="Filter by violation status",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Archieved violations",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Filter by city",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Filter by region",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ViolationCreateListController(request=request).execute()


class ViolationRegionCountListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = Violation

    @auto_schema(
        controller_map={200: ViolationRegionCountListController},
        tags=["Statistics"],
        operation_description="Violation Count Each Region",
        manual_parameters=[
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Filter violation created from this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-30T00:00:00+05:00",
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Filter violation created up to this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-31T23:59:59+05:00",
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ViolationRegionCountListController(request=request).execute()


class ViolationTypeCountListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = Violation

    @auto_schema(
        controller_map={200: ViolationTypeCountListController},
        tags=["Violation"],
        operation_description="Violation count each type",
    )
    def get(self, request, *args, **kwargs):
        return ViolationTypeCountListController(request=request).execute()


class ViolationOperatorViolationCalendarListAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ViolationOperatorViolationCalendarController},
        tags=["Violation"],
        operation_description="Violation Operator Violation Calendar",
    )
    def get(self, request, *args, **kwargs):
        return ViolationOperatorViolationCalendarController(request=request).execute()


class ViolationShaffofListAPIView(APIView):
    authentication_classes = [TokenAuthentication]

    @auto_schema(
        controller_map={200: ViolationShaffofListController},
        tags=["Violation"],
        operation_description="Violation shaffof list",
        manual_parameters=[
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="Filter violation by type",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ViolationShaffofListController(request=request).execute()


class ViolationReportPageAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ViolationReportPageController},
        tags=["ReportPage"],
        operation_description="Violation report page",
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
                description="Get violations according to status or type",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ViolationReportPageController(request=request).execute()


class ViolationExcelReportPageAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ViolationExcelReportPageController},
        tags=["ReportPage"],
        operation_description="Violation excel report page",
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
                description="Get violations according to status or type",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ViolationExcelReportPageController(request=request).execute()
