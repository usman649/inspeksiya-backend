from drf_yasg import openapi
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.core.permissions import IsOperatorPermission
from apps.core.core import APIViewObject
from apps.device.api.v1.controllers.camera import (
    CameraCreateListController,
    CameraUpdateDetailDeleteController, ImageListController,
)
from apps.device.models import Camera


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

class ImageListAPIView(APIView):
    @auto_schema(
        controller_map={200: ImageListController},
        tags=["Camera"],
        operation_description="Image list",
            manual_parameters=[
                openapi.Parameter(
                    name="camera_id",
                    in_=openapi.IN_QUERY,
                    description="Camera ID",
                    type=openapi.TYPE_INTEGER,

                ),
            ]
    )

    def get(self, request, *args, **kwargs):
        return ImageListController(request=request).execute()
