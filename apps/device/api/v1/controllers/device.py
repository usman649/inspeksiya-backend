from apps.core.exceptions import (
    BodyCameraAlreadyAttachedException,
    InspectorHasAlreadyBodyCamera,
    ValidationError,
    BodyCameraNotFoundException,
    InspectorNotFoundException,
)
from apps.core.models import Log
from apps.core.utils import save_log
from apps.device.api.v1.serializers import (
    BodyCameraSerializer,
    BodyCameraCreateUpdateSerializer,
    BodyCameraStreamSerializer,
    BodyCameraTrackingSerializer,
    BodyCameraTrackingParamsSerializer,
    BodyCameraQuantitySerializer,
    BodyCameraParamSerializer,
    BodyCameraShortSerializer,
    BodyCameraAttachSerializer,
    BodyCameraListSerializer,
    BodyCameraDetachSerializer,
    BodyCameraSyncSerializer,
)
from apps.device.api.v1.filters.device_filter import BodyCameraFilter
from rest_framework.response import Response
from apps.core.controllers import BaseCRUDController, BaseController
from apps.device.api.v1.business_logic import DeviceBusinessLogic
from config.settings import SERVER_IP_ADDRESS
from datetime import timedelta
from apps.device.models import BodyCamera, Camera, CameraVPN
from urllib.request import Request
from apps.authentication.models import User
from rest_framework import status, exceptions
from django.db.models import Sum


class BodyCameraDetailController(BaseController):
    response_serializer_class = BodyCameraShortSerializer
    serializer_class = BodyCameraCreateUpdateSerializer

    def __init__(self, request: Request, body_camera: BodyCamera):
        super().__init__(request)
        self.body_camera = body_camera

    def _execute(self, *args, **kwargs):
        return self.get_response_object(
            self.body_camera, context={"request": self.request}
        )


class CameraStatisticsController(BaseController):
    def _execute(self, *args, **kwargs):
        user = self.request.user
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            cameras = (
                Camera.objects.values("camera_type")
                .filter(is_active=True)
                .annotate(total=Sum("channel"))
                .values_list("camera_type", "total")
            )
            cameras_vpn = CameraVPN.objects.filter(is_active=True)
        else:
            cameras = (
                Camera.objects.filter(facility__region=user.region, is_active=True)
                .values("camera_type")
                .annotate(total=Sum("channel"))
                .values_list("camera_type", "total")
            )
            cameras_vpn = CameraVPN.objects.filter(is_active=True, facility__region=user.region)

        vpn_stats = {
            "ip": 0,
            "ptz": 0,
        }
        for vpn in cameras_vpn:
            vpn_stats[vpn.camera_vpn_type] += len(vpn.urls or [])

        cameras_stats = dict(cameras)
        ip_quantity = cameras_stats.get("ip", 0) + vpn_stats["ip"]
        ptz_quantity = cameras_stats.get("ptz", 0) + vpn_stats["ptz"]
        total_channels = ip_quantity + ptz_quantity

        return Response(
            data={
                "camera_quantity": total_channels,
                "ip_quantity": ip_quantity,
                "ptz_quantity": ptz_quantity,
            }
        )


class BodyCameraStatisticsController(BaseController):
    response_serializer_class = BodyCameraQuantitySerializer

    def _execute(self, *args, **kwargs):
        jsession = DeviceBusinessLogic.login_service()
        user = self.request.user
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            device_nos_list = BodyCamera.objects.values_list("device_no", flat=True)
        else:
            device_nos_list = BodyCamera.objects.filter(
                inspector__region=user.region
            ).values_list("device_no", flat=True)
        device_nos = ",".join(map(str, device_nos_list))

        response_data = DeviceBusinessLogic.locations_service(jsession, device_nos)
        body_camera_quantity = len(response_data)
        online_count = sum(1 for device in response_data if device.get("ol", 0) == 1)

        return self.get_response_object(
            obj={
                "body_camera_quantity": body_camera_quantity,
                "online_devices": online_count,
            },
            context={"request": self.request},
        )


class BodyCameraListController(BaseCRUDController):
    response_serializer_class = BodyCameraSerializer

    def get(self, *args, **kwargs):
        params = self.request.query_params
        serializer = BodyCameraParamSerializer(data=params)
        serializer.is_valid(raise_exception=True)

        user = self.request.user
        jsession = DeviceBusinessLogic.login_service()

        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            body_cameras = BodyCamera.objects.select_related("inspector")
        else:
            body_cameras = BodyCamera.objects.filter(
                inspector__region=user.region
            ).select_related("inspector")

        body_cameras = BodyCameraFilter(
            self.request.query_params, queryset=body_cameras
        ).qs

        device_nos = ",".join(str(cam.device_no) for cam in body_cameras)
        device_to_inspector = {cam.device_no: cam.inspector for cam in body_cameras}

        response_data = DeviceBusinessLogic.locations_service(jsession, device_nos)

        body_camera_quantity = len(response_data)
        online_count = len(
            [device for device in response_data if device.get("ol") == 1]
        )

        for device in response_data:
            di = int(device.get("di"))
            device["inspector"] = device_to_inspector.get(di)

        status = serializer.validated_data.get("status")
        if status in [True, 1, "True", "true", "1"]:
            response_data = [
                device for device in response_data if device.get("ol") == 1
            ]
        elif status in [False, 0, "False", "false", "0"]:
            response_data = [
                device for device in response_data if device.get("ol") == 0
            ]

        return Response(
            {
                "data": self.response_serializer_class(
                    response_data, many=True, context={"request": self.request}
                ).data,
                "statistics": {
                    "body_camera_quantity": body_camera_quantity,
                    "online_quantity": online_count,
                },
            }
        )


class BodyCameraStreamController(BaseController):
    response_serializer_class = BodyCameraStreamSerializer

    def _execute(self, *args, **kwargs):
        jsession = DeviceBusinessLogic.login_service()
        response_data = {
            "jsession": jsession,
            "request_type": 1,
            "channel_number": 0,
            "bitstream_type": 1,
            "base_url": SERVER_IP_ADDRESS,
        }

        return self.get_response_object(
            response_data,
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )


class BodyCameraTrackingController(BaseCRUDController):
    response_serializer_class = BodyCameraTrackingSerializer
    serializer_class = BodyCameraTrackingParamsSerializer

    def _execute(self, *args, **kwargs):
        params = self.request.query_params
        serializer = self.serializer_class(data=params)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data

        start_time = validated_data.get("start_time")
        end_time = validated_data.get("end_time")
        diff = end_time - start_time
        if diff.days >= 7:
            start_time = end_time - timedelta(days=6)

        response_data = DeviceBusinessLogic.tracking_service(
            device_no=params.get("device_no"),
            start_time=start_time,
            end_time=end_time,
        )
        data = [
            device
            for device in response_data
            if float(device.get("mlat")) != 0 or float(device.get("mlng")) != 0
        ]
        return self.get_response(data, many=True, context={"request": self.request})


class BodyCameraAttachController(BaseController):
    response_serializer_class = BodyCameraListSerializer
    serializer_class = BodyCameraAttachSerializer

    def build_inspector_detail(self, inspector):
        region = inspector.region

        return {
            "id": inspector.id,
            "full_name": inspector.full_name,
            "region": region.name if region else None,
            "region_choices": region.region_choices if region else None,
        }

    def build_body_camera_detail(self, body_camera):
        return {
            "id": body_camera.id,
            "device_no": body_camera.device_no,
        }

    def _execute(self, *args, **kwargs):
        body_camera_id = self.request.data.get("body_camera")
        inspector_id = self.request.data.get("inspector")
        if not body_camera_id or not inspector_id:
            raise ValidationError("body_camera and inspector are required")

        body_camera = BodyCamera.objects.filter(id=body_camera_id).first()
        if not body_camera:
            raise BodyCameraNotFoundException("Body camera not found")

        inspector = User.objects.filter(id=inspector_id).first()
        if not inspector:
            raise InspectorNotFoundException("Inspector not found")

        if body_camera.inspector:
            raise BodyCameraAlreadyAttachedException(
                detail={"inspector": self.build_inspector_detail(body_camera.inspector)}
            )

        if hasattr(inspector, "inspector_body_cam") and inspector.inspector_body_cam:
            raise InspectorHasAlreadyBodyCamera(
                detail={
                    "body_camera": self.build_body_camera_detail(
                        inspector.inspector_body_cam
                    )
                }
            )

        body_camera.inspector = inspector
        body_camera.save()

        payload = {
            "id": body_camera.id,
            "device_no": body_camera.device_no,
            "inspector_id": body_camera.inspector.id,
            "inspector_name": body_camera.inspector.full_name,
            "values": [{"field_name": "inspector", "old": None, "new": inspector.id}],
        }
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.BODY_CAMERA,
            action=Log.Action.ASSIGN_BODY_CAMERA,
            method=Log.Method.PATCH,
            payload=payload,
        )

        return self.get_response_object(body_camera, context={"request": self.request})


class BodyCameraDetachController(BaseController):
    serializer_class = BodyCameraDetachSerializer

    def _execute(self, *args, **kwargs):
        body_camera_id = self.request.data.get("body_camera")

        body_camera = BodyCamera.objects.filter(id=body_camera_id).first()
        if not body_camera:
            raise exceptions.NotFound("Body camera not found")

        inspector = body_camera.inspector
        body_camera.inspector = None
        body_camera.save()

        payload = {
            "device_no": body_camera.device_no,
            "inspector_name": inspector.full_name,
            "inspector_id": inspector.id,
            "values": [{"field_name": "inspector", "old": inspector.id, "new": None}],
        }
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.BODY_CAMERA,
            method=Log.Method.PATCH,
            action=Log.Action.DETACH_INSPECTOR,
            payload=payload,
        )

        return self.get_response_object(context={"request": self.request})


class BodyCameraController(BaseController):
    response_serializer_class = BodyCameraSerializer

    def _execute(self, *args, **kwargs):

        params = self.request.query_params
        serializer = BodyCameraParamSerializer(data=params)
        serializer.is_valid(raise_exception=True)

        user = self.request.user
        jsession = DeviceBusinessLogic.login_service()

        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            body_cameras = BodyCamera.objects.select_related("inspector")
        else:
            body_cameras = BodyCamera.objects.filter(
                inspector__region=user.region
            ).select_related("inspector")

        body_cameras = BodyCameraFilter(
            self.request.query_params, queryset=body_cameras
        ).qs

        device_nos = ",".join(str(cam.device_no) for cam in body_cameras)
        device_to_inspector = {cam.device_no: cam.inspector for cam in body_cameras}
        device_to_id = {cam.device_no: cam.id for cam in body_cameras}

        response_data = DeviceBusinessLogic.locations_service(jsession, device_nos)

        for device in response_data:
            di = int(device.get("di"))
            device["inspector"] = device_to_inspector.get(di)
            device["id"] = device_to_id.get(di)

        return self.get_paginated_response(
            response_data, context={"request": self.request}
        )


class BodyCameraSyncController(BaseCRUDController):
    serializer_class = BodyCameraSyncSerializer

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        payload = {"data": serializer.data}
        save_log(
            integration_name="Body Camera Server",
            log_type=Log.LogType.BODY_CAMERA,
            method=Log.Method.POST,
            action=Log.Action.SYNC_BODY_CAMERA,
            payload=payload,
        )

        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )
