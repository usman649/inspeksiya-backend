from requests import Response
from rest_framework import status

from apps.authentication.models import User
from apps.core.api.v1.filters.base import LogFilter
from apps.core.api.v1.serializers.event import (
    EventCreatUpdateSerializer,
)
from apps.core.api.v1.serializers.log import LogListSerializer
from apps.core.controllers import BaseCRUDController
from apps.core.controllers.controllers import BaseController
from apps.core.models import Event, Log
from apps.core.utils import make_payload_values_for_update, save_log
from apps.object.api.v1.serializers.object import (
    RegionSerializer,
    CitySerializer,
    CityCreateSerializer,
)
from apps.object.models import Region, City


class RegionController(BaseController):
    response_serializer_class = RegionSerializer

    def _execute(self, *args, **kwargs) -> Response:
        if self.request.user.get_role() in [
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_INSPECTOR,
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.REPUBLIC_COMPLAINANT,
            User.UserRoles.SUPERADMIN,
        ]:
            regions = Region.objects.all()
        else:
            regions = Region.objects.filter(id=self.request.user.region_id)
        return self.get_response(regions, many=True, status_code=status.HTTP_200_OK)


class CityController(BaseCRUDController):
    response_serializer_class = CitySerializer
    serializer_class = CityCreateSerializer

    def __init__(self, request, region_obj: Region):
        super().__init__(request)
        self.region_obj = region_obj

    def get(self, *args, **kwargs) -> Response:
        city = City.objects.filter(region=self.region_obj)
        return self.get_response(city, many=True, status_code=status.HTTP_200_OK)

    def post(self, *args, **kwargs):
        seralizer = self.serializer_class(data=self.request.data)
        seralizer.is_valid(raise_exception=True)
        city = seralizer.save(region=self.region_obj)
        return self.get_response_object(
            city, context={"request": self.request}, status_code=status.HTTP_201_CREATED
        )


class EventCreateController(BaseCRUDController):
    response_serializer_class = EventCreatUpdateSerializer
    serializer_class = EventCreatUpdateSerializer

    def post(self, *args, **kwargs) -> Response:
        serialize = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serialize.is_valid(raise_exception=True)
        event_obj = serialize.save(owner=self.request.user)

        payload = {"data": serialize.data}
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.EVENT,
            action=Log.Action.ADD,
            method=Log.Method.POST,
            payload=payload,
        )

        return self.get_response_object(event_obj, status_code=status.HTTP_201_CREATED)

    def get(self, *args, **kwargs) -> Response:
        events = Event.objects.all()
        return self.get_response(events, many=True, status_code=status.HTTP_200_OK)


class EventUpdateDeleteController(BaseCRUDController):
    response_serializer_class = EventCreatUpdateSerializer
    serializer_class = EventCreatUpdateSerializer

    def __init__(self, request, event_obj: Event):
        super().__init__(request)
        self.event_obj = event_obj

    def patch(self, *args, **kwargs) -> Response:
        old = self.serializer_class(self.event_obj).data
        serialize = self.serializer_class(
            data=self.request.data,
            instance=self.event_obj,
            partial=True,
            context={"request": self.request},
        )
        serialize.is_valid(raise_exception=True)
        event_obj = serialize.save(owner=self.request.user)

        new = serialize.data
        payload = {
            "id": event_obj.id,
            "values": make_payload_values_for_update(old, new),
        }
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.EVENT,
            action=Log.Action.UPDATE,
            method=Log.Method.PATCH,
            payload=payload,
        )

        return self.get_response_object(event_obj, status_code=status.HTTP_200_OK)

    def delete(self, *args, **kwargs) -> Response:
        data = self.serializer_class(self.event_obj).data
        self.event_obj.delete()

        payload = {"data": data}
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.EVENT,
            action=Log.Action.DELETE,
            method=Log.Method.DELETE,
            payload=payload,
        )

        return self.get_response_object(
            status_code=status.HTTP_204_NO_CONTENT,
            context={"request": self.request},
        )


class LogListController(BaseController):
    response_serializer_class = LogListSerializer

    def _execute(self, *args, **kwargs):
        user = self.request.user
        if user.role in [
            User.UserRoles.SUPERADMIN,
        ]:
            logs = Log.objects.all().order_by("-created_at")
        else:
            logs = Log.objects.exclude(method=Log.Method.ERROR)
        logs = LogFilter(
            self.request.query_params, queryset=logs, request=self.request
        ).qs
        return self.get_paginated_response(logs, context={"request": self.request})
