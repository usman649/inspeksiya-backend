from apps.device.api.v1.serializers import BodyCameraSerializer, BodyCameraCreateUpdateSerializer
from apps.core.controllers import BaseCRUDController
from apps.device.models import BodyCamera
from rest_framework import status
from apps.device.api.v1.business_logic import DeviceBusinessLogic

class BodyCameraCreateListController(BaseCRUDController):
    response_serializer_class = BodyCameraSerializer
    serializer_class = BodyCameraCreateUpdateSerializer

    def get(self, *args, **kwargs):
        jsession = DeviceBusinessLogic.login_service()
        response_data = DeviceBusinessLogic.locations_service(jsession)
        return self.get_response(
            response_data, context={"response": self.request}, many=True,
        )
    
    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        body_camera = serializer.save()
        return self.get_response_object(
            body_camera, 
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED
        )