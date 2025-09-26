from urllib.request import Request

from apps.core.controllers import BaseController
from apps.object.api.v1.serializers.object import (
    BuildingObjectShortSerializer,
    BuildingDetailSerializer,
)
from apps.object.models import BuildingObject
from rest_framework.response import Response


class BuildingListController(BaseController):
    response_serializer_class = BuildingObjectShortSerializer

    def _execute(self, *args, **kwargs):
        building_objects = BuildingObject.objects.all()
        return self.get_response(
            building_objects, many=True, context={"request": self.request}
        )


class BuildingDetailController(BaseController):
    response_serializer_class = BuildingDetailSerializer

    def __init__(self, request: Request, building_object: BuildingObject):
        super().__init__(request)
        self.building_object = building_object

    def _execute(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.building_object, context={"request": self.request}
        )
