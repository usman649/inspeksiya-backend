from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from apps.device.api.v1.controllers.device import BodyCameraCreateListController
from apps.core.swagger import auto_schema

class BodyCameraListAPIView(APIView):
    permission_classes = [
        IsAuthenticated
    ]

    @auto_schema(
        controller_map={200: BodyCameraCreateListController},
        tags=["BodyCamera"],
        operation_description="BodyCamera List",
        # manual_parameters=[],
    )
    def get(self, request, *args, **kwargs):
        return BodyCameraCreateListController(request=request).execute()
    
    @auto_schema(
        controller_map={201: BodyCameraCreateListController},
        tags=["BodyCamera"],
        operation_description="BodyCamera Create"
    )
    def post(self, request, *args, **kwargs):
        return BodyCameraCreateListController(request=request).execute()