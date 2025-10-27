from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.core.core import APIViewObject
from apps.violation.models import Violation
from apps.violation.api.v1.controllers.violation import (
    ViolationCreateListController,
    ViolationStatisticsController,
    ViolationUpdateDetailController,
)
from drf_yasg import openapi
from apps.core.permissions import IsOperatorPermission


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
                name="is_resolved",
                in_=openapi.IN_QUERY,
                description="Filter by resolved",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Filter by city",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ViolationCreateListController(request=request).execute()
