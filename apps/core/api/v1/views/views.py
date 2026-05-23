from rest_framework.permissions import IsAuthenticated

from rest_framework.views import APIView

from apps.core.core import APIViewObject
from apps.core.models import Event
from apps.core.permissions import IsRepublicOperatorPermission
from apps.core.swagger import auto_schema
from apps.core.api.v1.controllers.base import (
    RegionController,
    CityController,
    EventCreateController,
    EventUpdateDeleteController,
    LogListController,
)
from apps.object.api.v1.serializers.object import RegionSerializer
from apps.object.models import Region
from drf_yasg import openapi


class RegionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @auto_schema(
        controller_map={200: RegionSerializer},
        tags=["Region"],
        operation_description="Region list",
    )
    def get(self, request, *args, **kwargs):
        return RegionController(request=request).execute()


class RegionCitiesAPIView(APIViewObject):
    permission_classes = [IsAuthenticated]
    model = Region
    lookup_field = "id"

    @auto_schema(
        controller_map={200: CityController},
        tags=["Region"],
        operation_description="Region Cities list",
    )
    def get(self, request, *args, **kwargs):
        return CityController(request=request, region_obj=self.get_object()).execute()

    @auto_schema(
        controller_map={200: CityController},
        tags=["City"],
        operation_description="City create",
    )
    def post(self, request, *args, **kwargs):
        return CityController(request=request, region_obj=self.get_object()).execute()


class EventCreateUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @auto_schema(
        controller_map={201: EventCreateController},
        tags=["Event"],
        operation_description="Event create",
    )
    def post(self, request, *args, **kwargs):
        return EventCreateController(request=request).execute()

    @auto_schema(
        controller_map={200: EventCreateController},
        tags=["Event"],
        operation_description="Event list",
    )
    def get(self, request, *args, **kwargs):
        return EventCreateController(request=request).execute()


class EventUpdateDeleteAPIView(APIViewObject):
    permission_classes = [IsAuthenticated]
    model = Event
    lookup_field = "id"

    @auto_schema(
        controller_map={200: EventUpdateDeleteController},
        tags=["Event"],
        operation_description="Event update",
    )
    def patch(self, request, *args, **kwargs):
        return EventUpdateDeleteController(
            request=request, event_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: EventUpdateDeleteController},
        tags=["Event"],
        operation_description="Event delete",
    )
    def delete(self, request, *args, **kwargs):
        return EventUpdateDeleteController(
            request=request, event_obj=self.get_object()
        ).execute()


class LogListAPIView(APIView):
    permission_classes = [IsRepublicOperatorPermission]

    @auto_schema(
        controller_map={200: LogListController},
        tags=["Log"],
        operation_description="Log list",
        manual_parameters=[
            openapi.Parameter(
                name="user",
                in_=openapi.IN_QUERY,
                description="Log filter by user ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="log_type",
                in_=openapi.IN_QUERY,
                description="Log filter by log type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="method",
                in_=openapi.IN_QUERY,
                description="Log filter by method",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Conclution filter by start date",
                type=openapi.FORMAT_DATETIME,
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Conclution filter by end date",
                type=openapi.FORMAT_DATETIME,
            ),
            openapi.Parameter(
                name="is_integration",
                in_=openapi.IN_QUERY,
                description="Filter logs by integration",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return LogListController(request=request).execute()
