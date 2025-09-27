from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from drf_yasg import openapi
from apps.core.core import APIViewObject
from apps.object.api.v1.controllers.object import (
    BuildingListController,
    BuildingCRUDController,
)
from apps.object.api.v1.serializers.object import BuildingDetailSerializer
from apps.object.models import BuildingObject


class BuildingListAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
    ]

    @auto_schema(
        controller_map={200: BuildingListController},
        tags=["object"],
        operation_description="Building List",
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
                name="building_object_type",
                in_=openapi.IN_QUERY,
                description="Filter by building object type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="building_type",
                in_=openapi.IN_QUERY,
                description="Filter by building type",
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
        return BuildingListController(request=request).execute()

    @auto_schema(
        controller_map={201: BuildingCRUDController},
        tags=["object"],
        operation_description="Building Create",
    )
    def post(self, request, *args, **kwargs):
        return BuildingListController(request=request).execute()


class BuildingCRUDAPIView(APIViewObject):
    permission_classes = [
        IsAuthenticated,
    ]
    model = BuildingObject
    lookup_field = "id"

    @auto_schema(
        controller_map={200: BuildingCRUDController},
        tags=["object"],
        operation_description="Building Detail",
    )
    def get(self, request, *args, **kwargs):
        return BuildingCRUDController(
            request=request, building_object=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: BuildingDetailSerializer},
        operation_description="Building Update",
        tags=["object"],
    )
    def patch(self, request, *args, **kwargs):
        return BuildingCRUDController(
            request=request, building_object=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: BuildingDetailSerializer},
        operation_description="Building Delete",
        tags=["object"],
    )
    def delete(self, request, *args, **kwargs):
        return BuildingCRUDController(
            request=request, building_object=self.get_object()
        ).execute()
