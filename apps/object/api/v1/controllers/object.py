from urllib.request import Request

from rest_framework import status

from apps.core.controllers import BaseCRUDController
from apps.object.api.v1.filters.object_filter import FacilityFilter
from apps.object.api.v1.serializers.object import (
    FacilityShortSerializer,
    FacilityDetailSerializer,
    FacilityCreateUpdateSerializer,
)
from apps.object.models import Facility
from rest_framework.response import Response


class FacilityListController(BaseCRUDController):
    response_serializer_class = FacilityShortSerializer
    serializer_class = FacilityCreateUpdateSerializer

    def get(self, *args, **kwargs):
        facility_objects = Facility.objects.all()
        filterset = FacilityFilter(
            self.request.query_params, queryset=facility_objects
        )
        facility_objects = filterset.qs
        return self.get_paginated_response(
            facility_objects, context={"request": self.request}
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


class FacilityCRUDController(BaseCRUDController):
    response_serializer_class = FacilityDetailSerializer
    serializer_class = FacilityCreateUpdateSerializer

    def __init__(self, request: Request, facility: Facility):
        super().__init__(request)
        self.facility = facility

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.facility, context={"request": self.request}
        )

    def patch(self, *args, **kwargs) -> Response:
        serializer = FacilityCreateUpdateSerializer(
            instance=self.facility,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            self.facility, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        self.facility.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )
