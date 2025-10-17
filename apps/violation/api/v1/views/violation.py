from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.core.core import APIViewObject
from apps.violation.models import Violation
from apps.violation.api.v1.controllers.violation import (
    ViolationCreateListController,
    ViolationStatisticsController,
    ViolationUpdateDetailController,
)


class ViolationUpdateDetailAPIView(APIViewObject):
    permission_classes = [IsAuthenticated]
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
    permission_classes = [IsAuthenticated]

    @auto_schema(
        controller_map={201: ViolationStatisticsController},
        tags=["Statistics"],
        operation_description="Create violation",
    )
    def get(self, request, *args, **kwargs):
        return ViolationStatisticsController(request=request).execute()


class ViolationCreateListAPIView(APIView):
    permission_classes = [IsAuthenticated]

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
    )
    def get(self, request, *args, **kwargs):
        return ViolationCreateListController(request=request).execute()
