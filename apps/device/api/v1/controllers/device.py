from apps.device.api.v1.serializers import (
    BodyCameraSerializer,
    BodyCameraCreateUpdateSerializer,
    BodyCameraStreamSerializer,
    BodyCameraTrackingSerializer,
    BodyCameraTrackingParamsSerializer,
)
from apps.core.controllers import BaseCRUDController, BaseController
from rest_framework import status
from apps.device.api.v1.business_logic import DeviceBusinessLogic
from config.settings import SERVER_IP_ADDRESS
from datetime import datetime, timedelta


class BodyCameraCreateListController(BaseCRUDController):
    response_serializer_class = BodyCameraSerializer
    serializer_class = BodyCameraCreateUpdateSerializer

    def get(self, *args, **kwargs):
        jsession = DeviceBusinessLogic.login_service()
        response_data = DeviceBusinessLogic.locations_service(jsession)
        return self.get_response(
            response_data,
            context={"response": self.request},
            many=True,
        )

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        body_camera = serializer.save()
        return self.get_response_object(
            body_camera,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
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

        fmt = "%Y-%m-%d %H:%M:%S"
        start_time = datetime.strptime(params.get("start_time"), fmt)
        end_time = datetime.strptime(params.get("end_time"), fmt)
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
