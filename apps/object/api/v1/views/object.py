from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.core.core import APIViewObject
from apps.object.api.v1.controllers.object import (
    BuildingListController,
    BuildingDetailController,
)
from apps.object.models import BuildingObject


class BuildingListAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
    ]

    @auto_schema(
        controller_map={200: BuildingListController},
        tags=["object"],
        operation_description="Building List",
    )
    def get(self, request, *args, **kwargs):
        return BuildingListController(request=request).execute()


class BuildingDetailAPIView(APIViewObject):
    permission_classes = [
        IsAuthenticated,
    ]
    model = BuildingObject
    lookup_field = "id"

    @auto_schema(
        controller_map={200: BuildingDetailController},
        tags=["object"],
        operation_description="Building Detail",
    )
    def get(self, request, *args, **kwargs):
        return BuildingDetailController(
            request=request, building_object=self.get_object()
        ).execute()
