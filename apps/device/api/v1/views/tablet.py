from rest_framework.views import APIView
from apps.core.permissions import IsHrPermission
from apps.core.swagger import auto_schema
from apps.device.api.v1.controllers.tablet import TabletCreateUpdateController


class TabletCreateUpdateAPIView(APIView):
    permission_classes = [IsHrPermission]

    @auto_schema(
        controller_map={200: TabletCreateUpdateController},
        tags=["Tablets"],
        operation_description="Tablet create or update",
    )
    def patch(self, request, *args, **kwargs):
        return TabletCreateUpdateController(request=request).execute()
