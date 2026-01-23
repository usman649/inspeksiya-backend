from urllib.request import Request

from rest_framework import status
from rest_framework.response import Response

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.core.models import Log
from apps.core.utils import save_log, make_payload_values_for_update
from apps.device.api.v1.serializers.camera import (
    CameraResponseSerializer,
    CameraCreateUpdateSerializer,
    CameraVPNListSerializer,
    CameraVPNCreateSerializer,
    CameraVPNSerializer,
    CameraVPNUpdateSerializer,
)
from apps.device.models import Camera, CameraVPN
from apps.device.api.v1.filters.device_filter import CameraFilter


class CameraCreateListController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def post(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        camera = serializer.save()

        payload = {"data": serializer.data}
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            payload=payload,
        )

        return self.get_response_object(
            camera,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )

    def get_queryset(self):
        if self.request.user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return Camera.objects.filter(is_active=True)
        return Camera.objects.filter(
            facility__region=self.request.user.region, is_active=True
        )

    def get(self, *args, **kwargs) -> Response:
        cameras = CameraFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(cameras, context={"request": self.request})


class CameraUpdateDetailDeleteController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def __init__(self, request: Request, camera_obj: Camera):
        super().__init__(request)
        self.camera_obj = camera_obj

    def patch(self, *args, **kwargs):
        old = self.serializer_class(self.camera_obj).data
        serializer = self.serializer_class(
            data=self.request.data, instance=self.camera_obj, partial=True
        )
        serializer.is_valid(raise_exception=True)
        camera_obj = serializer.save()

        new = serializer.data
        payload = {
            "id": camera_obj.id,
            "values": make_payload_values_for_update(old, new),
        }
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.PATCH,
            action=Log.Action.UPDATE,
            payload=payload,
        )

        return self.get_response_object(camera_obj, context={"request": self.request})

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.camera_obj, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        data = self.serializer_class(self.camera_obj).data
        self.camera_obj.delete()

        payload = {"data": data}
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.DELETE,
            action=Log.Action.DELETE,
            payload=payload,
        )

        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )


class CameraVPNListController(BaseController):
    response_serializer_class = CameraVPNListSerializer

    def get_queryset(self):
        if self.request.user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return CameraVPN.objects.filter(is_active=True)
        return CameraVPN.objects.filter(
            facility__region=self.request.user.region, is_active=True
        )

    def _execute(self, *args, **kwargs) -> Response:
        cameras_vpn = self.get_queryset()
        return self.get_paginated_response(
            cameras_vpn, context={"request": self.request}
        )


class CameraVPNCreateController(BaseController):
    response_serializer_class = CameraVPNSerializer
    serializer_class = CameraVPNCreateSerializer

    def _execute(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        camera_vpn = serializer.save()

        response = {
            "id": camera_vpn.id,
            "private_key": "WEusLGs9eH2yIzeFpEKfJm7ymB/ZraFmVhp96alfJmg=",
            "address": "12.100.0.3/32",
            "public_key": "b+bBDIiGNB82uJXPrsqtDsByNLkod7fBcu3R3p2l/3U=",
            "allowed_ip": "12.0.0.1/24",
            "endpoint": "93.188.84.64:51820",
            "persistent_keep_alive": 25,
        }

        return self.get_response_object(
            response,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class CameraVPNUpdateController(BaseCRUDController):
    serializer_class = CameraVPNUpdateSerializer

    def __init__(self, request: Request, camera_vpn_obj: Camera):
        super().__init__(request)
        self.camera_vpn_obj = camera_vpn_obj

    def patch(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, instance=self.camera_vpn_obj, partial=True
        )
        serializer.is_valid(raise_exception=True)
        camera_vpn_obj = serializer.save()

        return self.get_response_object(
            camera_vpn_obj, context={"request": self.request}
        )
