from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.object.api.v1.controllers.object_map import FacilityMapController
from drf_yasg import openapi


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
                name="region",
                in_=openapi.IN_QUERY,
                description="Filter by region ID",
                type=openapi.TYPE_INTEGER,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityMapController(request=request).execute()
