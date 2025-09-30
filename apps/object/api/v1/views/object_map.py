from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from drf_yasg import openapi
from apps.object.api.v1.controllers.object_map import FacilityMapController


class FacilityMapListAPIView(APIView):
    permission_classes = [
        AllowAny,
    ]

    @auto_schema(
        controller_map={200: FacilityMapController},
        tags=["Facility Map"],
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
        return FacilityMapController(request=request).execute()
