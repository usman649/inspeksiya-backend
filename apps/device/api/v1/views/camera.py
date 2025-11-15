from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.core.permissions import IsOperatorPermission
from apps.core.core import APIViewObject
from apps.device.api.v1.controllers.camera import (
    CameraCreateListController,
    CameraUpdateDetailDeleteController,
)
from apps.device.models import Camera
from drf_yasg import openapi


class CameraCreateListAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={201: CameraCreateListController},
        tags=["Camera"],
        operation_description="Camera Create",
    )
    def post(self, request, *args, **kwargs):
        return CameraCreateListController(request=self.request).execute()

    @auto_schema(
        controller_map={200: CameraCreateListController},
        tags=["Camera"],
        operation_description="Camera list",
        manual_parameters=[
            openapi.Parameter(
                name="name",
                in_=openapi.IN_QUERY,
                description="Camera search by name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="facility_name",
                in_=openapi.IN_QUERY,
                description="Camera search by facility name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="task_id",
                in_=openapi.IN_QUERY,
                description="Camera search by task_id",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="device_no",
                in_=openapi.IN_QUERY,
                description="Camera search by device_no",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Camera filter by region ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="facility_id",
                in_=openapi.IN_QUERY,
                description="Camera filter by facility ID",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return CameraCreateListController(request=self.request).execute()


class CameraUpdateDetailDeleteAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = Camera
    lookup_field = "id"

    @auto_schema(
        controller_map={200: CameraUpdateDetailDeleteController},
        tags=["Camera"],
        operation_description="Camera detail",
    )
    def get(self, request, *args, **kwargs):
        return CameraUpdateDetailDeleteController(
            request=request, camera_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: CameraUpdateDetailDeleteController},
        tags=["Camera"],
        operation_description="Camera update",
    )
    def patch(self, request, *args, **kwargs):
        return CameraUpdateDetailDeleteController(
            request=request, camera_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: CameraUpdateDetailDeleteController},
        tags=["Camera"],
        operation_description="Camera delete",
    )
    def delete(self, request, *args, **kwargs):
        return CameraUpdateDetailDeleteController(
            request=request, camera_obj=self.get_object()
        ).execute()
