from apps.device.api.v1.serializers import (
BodyCameraSerializer,
BodyCameraCreateUpdateSerializer,
BodyCameraStreamSerializer,
    BodyCameraTrackingSerializer,
    BodyCameraTrackingParamsSerializer,
    BodyCameraQuantitySerializer,
    BodyCameraParamSerializer,
    BodyCameraShortSerializer, BodyCameraInspectorSerializer,
)
from rest_framework.response import Response
from apps.core.controllers import BaseCRUDController, BaseController
from rest_framework import status
from apps.device.api.v1.business_logic import DeviceBusinessLogic
from config.settings import SERVER_IP_ADDRESS
from datetime import timedelta
from apps.device.models import BodyCamera, Camera
from urllib.request import Request
from apps.authentication.models import User
from django.db.models import Count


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


class BodyCameraUpdateCreateController(BaseController):
    response_serializer_class = BodyCameraShortSerializer
    serializer_class = BodyCameraCreateUpdateSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)

        instance, _ = BodyCamera.objects.update_or_create(
            inspector=serializer.validated_data.get("inspector"),
            defaults={
                "device_no": serializer.validated_data.get("device_no"),
                "body_camera_type": serializer.validated_data.get("body_camera_type"),
                "given_at": serializer.validated_data.get("given_at"),
            },
        )
        return self.get_response_object(
            instance,
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )


class CameraStatisticsController(BaseController):

    def _execute(self, *args, **kwargs):
        user = self.request.user
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            cameras = (
                Camera.objects.values("camera_type")
                .annotate(total=Count("id"))
                .values_list("camera_type", "total")
            )
        else:
            cameras = (
                Camera.objects.filter(facility__region=user.region)
                .values("camera_type")
                .annotate(total=Count("id"))
                .values_list("camera_type", "total")
            )

        cameras_stats = dict(cameras)

        return Response(
            data={
                "camera_quantity": Camera.objects.count(),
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
                inspector__city__region=user.region
            ).values_list("device_no", flat=True)
        device_nos = ",".join(map(str, device_nos_list))

        response_data = DeviceBusinessLogic.locations_service(jsession, device_nos)
        body_camera_quantity = len(device_nos_list)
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
            body_camera_data = BodyCamera.objects.values_list("inspector", "device_no")
        else:
            body_camera_data = BodyCamera.objects.filter(
                inspector__city__region=user.region
            ).values_list("inspector", "device_no")

        inspector_ids = []
        device_nos_list = []
        for item in body_camera_data:
            inspector_ids.append(item[0])
            device_nos_list.append(str(item[1]))

        device_nos = ",".join(device_nos_list)
        response_data = DeviceBusinessLogic.locations_service(jsession, device_nos)
        body_camera_quantity = len(response_data)
        online_count = sum(1 for device in response_data if device.get("ol") == 1)

        inspectors = User.objects.in_bulk(inspector_ids)
        for index, device in enumerate(response_data):
            device["inspector"] = inspectors.get(inspector_ids[index])

        if serializer.validated_data.get("status") in (0, 1):
            filtered_data = [
                device
                for device in response_data
                if device.get("ol") == int(params.get("status"))
            ]
            return Response(
                {
                    "data": self.response_serializer_class(
                        filtered_data, many=True, context={"request": self.request}
                    ).data,
                    "statistics": {
                        "body_camera_quantity": body_camera_quantity,
                        "online_quantity": online_count,
                    },
                }
            )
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

class BodyCameraInspectorController(BaseCRUDController):
    queryset = BodyCamera.objects.all()
    serializer_class = BodyCameraInspectorSerializer
    lookup_field = "id"

    def patch(self, request, *args, **kwargs):
        cam_id = kwargs.get(self.lookup_field)
        bodycamera = self.queryset.filter(id=cam_id).first()

        if not bodycamera:
            return Response({"detail": "Bodycamera topilmadi"}, status=404)

        inspector_id = request.data.get("inspector_id")
        if not inspector_id:
            return Response({"detail": "inspector_id kerak"}, status=400)

        inspector = User.objects.filter(id=inspector_id).first()
        if not inspector:
            return Response({"detail": "inspector not found"}, status=404)

        bodycamera.inspector = inspector
        bodycamera.save(update_fields=["inspector"])

        data = self.serializer_class(bodycamera, context={"request": request}).data
        return Response(data, 200)

    def delete(self, request, *args, **kwargs):
        cam_id = kwargs.get(self.lookup_field)
        bodycamera = self.queryset.filter(id=cam_id).first()

        if not bodycamera:
            return Response({"detail": "BodyCamera not found"}, status=404)

        bodycamera.inspector = None
        bodycamera.save(update_fields=["inspector"])

        return Response(status=204)