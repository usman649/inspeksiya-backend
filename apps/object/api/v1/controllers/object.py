from urllib.request import Request

from rest_framework import status

from apps.core.controllers import BaseCRUDController
from apps.object.api.v1.filters.object_filter import BuildingObjectFilter
from apps.object.api.v1.serializers.object import (
    BuildingObjectShortSerializer,
    BuildingDetailSerializer,
    BuildingObjectCreateUpdateSerializer,
)
from apps.object.models import BuildingObject
from rest_framework.response import Response


class BuildingListController(BaseCRUDController):
    response_serializer_class = BuildingObjectShortSerializer
    serializer_class = BuildingObjectCreateUpdateSerializer

    def get(self, *args, **kwargs):
        building_objects = BuildingObject.objects.all()
        filterset = BuildingObjectFilter(
            self.request.query_params, queryset=building_objects
        )
        building_objects = filterset.qs
        return self.get_paginated_response(
            building_objects, context={"request": self.request}
        )

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        building_object = serializer.save()
        return self.get_response_object(
            building_object,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class BuildingCRUDController(BaseCRUDController):
    response_serializer_class = BuildingDetailSerializer
    serializer_class = BuildingObjectCreateUpdateSerializer

    def __init__(self, request: Request, building_object: BuildingObject):
        super().__init__(request)
        self.building_object = building_object

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.building_object, context={"request": self.request}
        )

    def patch(self, *args, **kwargs) -> Response:
        serializer = BuildingObjectCreateUpdateSerializer(
            instance=self.building_object,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            self.building_object, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        self.building_object.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )
