from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from drf_yasg import openapi
from apps.core.core import APIViewObject
from apps.object.api.v1.controllers.object import (
    FacilityListController,
    FacilityCRUDController,
)
from apps.object.api.v1.serializers.object import FacilityDetailSerializer
from apps.object.models import Facility


class FacilityListAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
    ]

    @auto_schema(
        controller_map={200: FacilityListController},
        tags=["facility"],
        operation_description="Facility List",
        manual_parameters=[
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Filter by city ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="name",
                in_=openapi.IN_QUERY,
                description="Filter by name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="facility_ownership",
                in_=openapi.IN_QUERY,
                description="Filter by facility ownership",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="facility_type",
                in_=openapi.IN_QUERY,
                description="Filter by facility type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="status",
                in_=openapi.IN_QUERY,
                description="Filter by status",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityListController(request=request).execute()

    @auto_schema(
        controller_map={201: FacilityCRUDController},
        tags=["object"],
        operation_description="Facility Create",
    )
    def post(self, request, *args, **kwargs):
        return FacilityListController(request=request).execute()


class FacilityCRUDAPIView(APIViewObject):
    permission_classes = [
        IsAuthenticated,
    ]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={200: FacilityCRUDController},
        tags=["facility"],
        operation_description="Facility Detail",
    )
    def get(self, request, *args, **kwargs):
        return FacilityCRUDController(
            request=request, facility=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: FacilityDetailSerializer},
        operation_description="Facility Update",
        tags=["object"],
    )
    def patch(self, request, *args, **kwargs):
        return FacilityCRUDController(
            request=request, facility=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: FacilityDetailSerializer},
        operation_description="Facility Delete",
        tags=["facility"],
    )
    def delete(self, request, *args, **kwargs):
        return FacilityCRUDController(
            request=request, facility=self.get_object()
        ).execute()
