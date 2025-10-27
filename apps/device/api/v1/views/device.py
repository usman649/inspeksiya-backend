from rest_framework.views import APIView
from apps.device.api.v1.controllers.device import (
    BodyCameraCreateListController,
    BodyCameraStreamController,
    BodyCameraTrackingController,
    BodyCameraStatisticsController,
    CameraStatisticsController,
)
from apps.core.swagger import auto_schema
from drf_yasg import openapi
from apps.core.permissions import IsOperatorPermission, IsComplainantPermission


class CameraStatisticsAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraStatisticsController},
        tags=["Statistics"],
        operation_description="Camera Statistics",
    )
    def get(self, request, *args, **kwargs):
        return CameraStatisticsController(request=request).execute()


class BodyCameraStatisticsAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraStatisticsController},
        tags=["Statistics"],
        operation_description="BodyCamera Statistics",
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraStatisticsController(request=request).execute()


class BodyCameraListAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraCreateListController},
        tags=["BodyCamera"],
        operation_description="BodyCamera List",
        manual_parameters=[
            openapi.Parameter(
                name="status",
                in_=openapi.IN_QUERY,
                description="Body camera statis (is_active)",
                type=openapi.TYPE_INTEGER,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraCreateListController(request=request).execute()

    @auto_schema(
        controller_map={201: BodyCameraCreateListController},
        tags=["BodyCamera"],
        operation_description="BodyCamera Create",
    )
    def post(self, request, *args, **kwargs):
        return BodyCameraCreateListController(request=request).execute()


class BodyCameraStreamAPIView(APIView):
    permission_classes = [IsOperatorPermission | IsComplainantPermission]

    @auto_schema(
        controller_map={200: BodyCameraStreamController},
        tags=["BodyCamera"],
        operation_descriptino="BodyCamera Stream",
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraStreamController(request=request).execute()


class BodyCameraTrackingAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraTrackingController},
        tags=["BodyCamera"],
        operation_description="BodyCamera Tracking",
        manual_parameters=[
            openapi.Parameter(
                name="device_no",
                in_=openapi.IN_QUERY,
                description="Device number",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="start_time",
                in_=openapi.IN_QUERY,
                description="Body camera tracking start time",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="end_time",
                in_=openapi.IN_QUERY,
                description="Body camera tracking ent time",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraTrackingController(request=request).execute()
