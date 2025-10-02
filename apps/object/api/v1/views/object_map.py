from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from apps.core.swagger import auto_schema
from apps.object.api.v1.controllers.object_map import FacilityMapController


class FacilityMapListAPIView(APIView):
    permission_classes = [
        AllowAny,
    ]

    @auto_schema(
        controller_map={200: FacilityMapController},
        tags=["Facility Map"],
        operation_description="Facility List",
    )
    def get(self, request, *args, **kwargs):
        return FacilityMapController(request=request).execute()
