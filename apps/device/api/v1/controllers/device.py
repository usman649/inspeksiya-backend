from apps.core.exceptions import (
    BodyCameraAlreadyAttachedException,
    BodyCameraNotFoundException,
)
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
from apps.device.models import BodyCamera, Camera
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


class BodyCameraUpdateController(BaseCRUDController):
    response_serializer_class = BodyCameraShortSerializer
    serializer_class = BodyCameraCreateUpdateSerializer

    def __init__(self, request, body_camera):
        super().__init__(request)
        self.body_camera = body_camera

    def build_inspector_detail(self, inspector):
        region = inspector.region

        return {
            "id": inspector.id,
            "full_name": inspector.full_name,
            "region": region.name if region else None,
            "region_choices": region.region_choices if region else None,
        }

    def patch(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.body_camera,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        device_no = self.request.data.get("device_no")
        new_inspector = serializer.validated_data.get("inspector")

        body_camera = BodyCamera.objects.filter(device_no=device_no).first()

        if not body_camera:
            raise BodyCameraNotFoundException(message="Body camera not found")

        existing_camera = (
            BodyCamera.objects.filter(device_no=device_no)
            .exclude(id=self.body_camera.id)
            .first()
        )
        if existing_camera and existing_camera.inspector:
            raise BodyCameraAlreadyAttachedException(
                detail={
                    "inspector": self.build_inspector_detail(existing_camera.inspector)
                }
            )

        if self.body_camera.inspector and new_inspector:
            if self.body_camera.inspector_id != new_inspector.id:
                raise BodyCameraAlreadyAttachedException(
                    detail={
                        "inspector": self.build_inspector_detail(
                            self.body_camera.inspector
                        )
                    }
                )

        if new_inspector:
            attached_camera = (
                BodyCamera.objects.filter(inspector=new_inspector)
                .exclude(id=self.body_camera.id)
                .first()
            )
            if attached_camera:
                raise BodyCameraAlreadyAttachedException(
                    detail={"inspector": self.build_inspector_detail(new_inspector)}
                )

        response = serializer.save()
        return self.get_response_object(
            response, status_code=status.HTTP_200_OK, context={"request": self.request}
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
        else:
            cameras = (
                Camera.objects.filter(facility__region=user.region, is_active=True)
                .values("camera_type")
                .annotate(total=Sum("channel"))
                .values_list("camera_type", "total")
            )

        cameras_stats = dict(cameras)
        total_channels = sum(cameras_stats.values())
        return Response(
            data={
                "camera_quantity": total_channels,
                "ip_quantity": cameras_stats.get("ip", 0),
                "ptz_quantity": cameras_stats.get("ptz", 0),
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

    def _execute(self, *args, **kwargs):
        body_camera_id = self.request.data.get("body_camera")
        inspector_id = self.request.data.get("inspector")

        if not body_camera_id or not inspector_id:
            raise exceptions.ValidationError("body_camera and inspector are required")

        body_camera = BodyCamera.objects.filter(id=body_camera_id).first()
        if not body_camera:
            raise exceptions.NotFound("Body camera not found")

        inspector = User.objects.filter(id=inspector_id).first()
        if not inspector:
            raise exceptions.NotFound("Inspector not found")

        if body_camera.inspector:
            body_camera.inspector = None
            body_camera.save()

        if hasattr(inspector, "inspector_body_cam") and inspector.inspector_body_cam:
            old_body_cam = inspector.inspector_body_cam
            old_body_cam.inspector = None
            old_body_cam.save()

        body_camera.inspector = inspector
        body_camera.save()

        return self.get_response_object(body_camera, context={"request": self.request})


class BodyCameraDetachController(BaseController):
    serializer_class = BodyCameraDetachSerializer

    def _execute(self, *args, **kwargs):
        body_camera_id = self.request.data.get("body_camera")

        body_camera = BodyCamera.objects.filter(id=body_camera_id).first()
        if not body_camera:
            raise exceptions.NotFound("Body camera not found")

        body_camera.inspector = None
        body_camera.save()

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
        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )
