from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from apps.authentication.models import User
from apps.core.swagger import auto_schema
from apps.core.permissions import IsOperatorPermission, IsRepublicOperatorPermission
from apps.core.core import APIViewObject
from apps.device.api.v1.controllers.camera import (
    CameraCreateListController,
    CameraUpdateDetailDeleteController,
    CameraVPNListController,
    CameraVPNCreateController,
    CameraVPNStatisticsController,
    CameraVPNUpdateDetailController,
    CameraVPNUrlCreateController,
    CameraVPNUrlUpdateController,
    CameraAndCameraVPNStatisticsController,
    CameraVPNUrlDeleteController,
    CameraVPNUrlListController,
    CameraVPNOperatorCreateController, CameraVPNUrlActiveController, CameraVpnUrlStatisticController
)
from apps.device.api.v1.filters.camera import CameraVPNFilter, CameraVPNUrlStatisticFilter, CameraVPNUrlFilter
from apps.device.api.v1.serializers.camera import CameraVPNUrlActiveSerializer
from apps.device.models import Camera, CameraVPN, CameraVPNUrl
from drf_yasg import openapi
from django.core.cache import cache


class CameraCreateListAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsRepublicOperatorPermission()]
        return [IsOperatorPermission()]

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
                name="search",
                in_=openapi.IN_QUERY,
                description="Camera search by "
                "name, task_id, facility_name or device_no",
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


class CameraVPNListAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNListController},
        tags=["CameraVPN"],
        operation_description="Camera VPN list",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by " "name or address",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="user",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by user ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="facility",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by facility",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by city",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="camera_vpn_type",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by camera_vpn_type",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return CameraVPNListController(request=request).execute()


class CameraVPNCreateAPIVIew(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNCreateController},
        tags=["CameraVPN"],
        operation_description="Camera VPN create",
    )
    def post(self, request, *args, **kwargs):
        return CameraVPNCreateController(request=request).execute()


class CameraVPNUpdateDetailAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = CameraVPN
    lookup_field = "id"

    @auto_schema(
        controller_map={200: CameraVPNUpdateDetailController},
        tags=["CameraVPN"],
        operation_description="Camera VPN detail",
    )
    def get(self, request, *args, **kwargs):
        return CameraVPNUpdateDetailController(
            request=request, camera_vpn_obj=self.get_object()
        ).execute()
    
    @auto_schema(
        controller_map={200: CameraVPNUpdateDetailController},
        tags=["CameraVPN"],
        operation_description="Camera VPN update"
    )
    def patch(self, request, *args, **kwargs):
        return CameraVPNUpdateDetailController(
            request=request, camera_vpn_obj=self.get_object()
        ).execute()
    

class CameraVPNUrlCreateAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNUrlCreateController},
        tags=["CameraVPN"],
        operation_description="Camera VPN url create",
    )
    def post(self, request, *args, **kwargs):
        return CameraVPNUrlCreateController(request=request).execute()


class CameraVPNUrlUpdateAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = CameraVPNUrl
    lookup_field = "id"

    @auto_schema(
        controller_map={200: CameraVPNUrlUpdateController},
        tags=["CameraVPN"],
        operation_description="Camera VPN url update",
    )
    def patch(self, request, *args, **kwargs):
        return CameraVPNUrlUpdateController(
            request=request, camera_vpn_url_obj=self.get_object()
        ).execute()


class CameraVPNUrlDeleteAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = CameraVPNUrl
    lookup_field = "id"

    @auto_schema(
        controller_map={204: CameraVPNUrlDeleteController},
        tags=["CameraVPN"],
        operation_description="Camera VPN url delete",
    )
    def delete(self, request, *args, **kwargs):
        return CameraVPNUrlDeleteController(
            request=request, camera_obj=self.get_object()).execute()

class CameraVPNStatisticsAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNStatisticsController},
        tags=["Statistics"],
        operation_description="Camera VPN statistics",
    )
    def get(self, request, *args, **kwargs):
        return CameraVPNStatisticsController(
            request=request
        ).execute()
    

class CameraAndCameraVPNStatisticsAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraAndCameraVPNStatisticsController},
        tags=["Statistics"],
        operation_description="Camera VPN statistics",
    )
    def get(self, request, *args, **kwargs):
        return CameraAndCameraVPNStatisticsController(
            request=request
        ).execute()


class CameraVPNUrlListAPIView(APIView):
    permission_classes = [IsRepublicOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNUrlListController},
        tags=["CameraVPN"],
        operation_description="Camera VPN url list"
    )
    def get(self, request, *args, **kwargs):
        return CameraVPNUrlListController(
            request=request
        ).execute()


class CameraVPNOperatorCreateAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNOperatorCreateController},
        tags=["CameraVPN"],
        operation_description="Camera VPN operator create"
    )
    def post(self, request, *args, **kwargs):
        return CameraVPNOperatorCreateController(
            request=request
        ).execute()

class CameraVPNUrlActiveAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: CameraVPNUrlActiveController},
        tags=["CameraVPN"],
        operation_description="Camera VPN url Active",
        manual_parameters=[
            openapi.Parameter(
                name="facility",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by facility",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by city",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="status",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by status",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="Camera VPN search by type",
                type=openapi.TYPE_STRING,
                enum=['other', 'ezviz', 'dahua', 'hikvision']
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        if request.user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            cache_key = 'vpn_camera_statistics'
        else:
            cache_key = f'vpn_camera_statistics_{request.user.region.id}'

        cached_data = cache.get(cache_key)

        if cached_data:
            details = cached_data.get("details", [])
            filtered_details = CameraVPNUrlFilter.filter_json(details, request.query_params)

            cached_data.update({
                "details": filtered_details
            })
            return Response(cached_data, status=200)

        return CameraVPNUrlActiveController(
            request=request
        ).execute()

class CameraVpnUrlStatisticAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    @auto_schema(
        controller_map={200: CameraVpnUrlStatisticController},
        tags=["CameraVPN"],
        operation_description="Camera VPN url statistics",
        manual_parameters=[
            openapi.Parameter(
                "start_date",
                openapi.IN_QUERY,
                description="Filter by start date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format="date",
            ),
            openapi.Parameter(
                "end_date",
                openapi.IN_QUERY,
                description="Filter by end date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format="date",
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return CameraVpnUrlStatisticController(request=request).execute()