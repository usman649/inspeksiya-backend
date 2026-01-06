from rest_framework.views import APIView
from apps.device.api.v1.controllers.device import (
    BodyCameraListController,
    BodyCameraStreamController,
    BodyCameraTrackingController,
    BodyCameraStatisticsController,
    CameraStatisticsController,
    BodyCameraDetailController,
    BodyCameraUpdateController,
    BodyCameraAttachController,
    BodyCameraDetachController,
    BodyCameraController,
    BodyCameraSyncController,
)
from apps.core.swagger import auto_schema
from drf_yasg import openapi
from apps.core.permissions import (
    IsComplainantPermission,
    IsHrPermission,
    IsOperatorPermission,
)
from apps.core.core import APIViewObject
from apps.device.models import BodyCamera


class BodyCameraDetailAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = BodyCamera
    lookup_field = "id"

    @auto_schema(
        controller_map={200: BodyCameraDetailController},
        tags=["BodyCamera"],
        operation_description="BodyCamera detail",
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraDetailController(request=request).execute()


class BodyCameraUpdateAPIView(APIViewObject):
    permission_classes = [IsHrPermission]
    model = BodyCamera
    lookup_field = "id"

    @auto_schema(
        controller_map={200: BodyCameraUpdateController},
        tags=["BodyCamera"],
        operation_description="BodyCamera update",
    )
    def patch(self, request, *args, **kwargs):
        return BodyCameraUpdateController(
            request=request, body_camera=self.get_object()
        ).execute()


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
        controller_map={200: BodyCameraListController},
        tags=["BodyCamera"],
        operation_description="BodyCamera List",
        manual_parameters=[
            openapi.Parameter(
                name="status",
                in_=openapi.IN_QUERY,
                description="Body camera statis (is_active)",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Body camera filter by region",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraListController(request=request).execute()


class BodyCameraStreamAPIView(APIView):
    permission_classes = [
        IsHrPermission | IsComplainantPermission | IsOperatorPermission
    ]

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


class BodyCameraAttachAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraAttachController},
        tags=["BodyCamera"],
        operation_description="Body camera attach",
    )
    def patch(self, request, *args, **kwargs):
        return BodyCameraAttachController(request=request).execute()


class BodyCameraDetachAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraDetachController},
        tags=["BodyCamera"],
        operation_description="Body camera detach",
    )
    def patch(self, request, *args, **kwargs):
        return BodyCameraDetachController(request=request).execute()


class BodyCameraAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraController},
        tags=["BodyCamera"],
        operation_description="Body camera list",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Search device_no",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="body_camera_type",
                in_=openapi.IN_QUERY,
                description="Filter by body_camera_type",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraController(request=request).execute()


class BodyCameraSyncAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: BodyCameraSyncController},
        tags=["BodyCamera"],
        operation_description="Body camera sync",
    )
    def post(self, request, *args, **kwargs):
        return BodyCameraSyncController(request=request).execute()
