from apps.device.api.v1.serializers import (
    BodyCameraSerializer,
    BodyCameraCreateUpdateSerializer,
    BodyCameraStreamSerializer,
)
from apps.core.controllers import BaseCRUDController
from rest_framework import status
from apps.device.api.v1.business_logic import DeviceBusinessLogic
from config.settings import SERVER_IP_ADDRESS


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


class BodyCameraCRUDController(BaseCRUDController):
    response_serializer_class = BodyCameraStreamSerializer

    def get(self, *args, **kwargs):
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
