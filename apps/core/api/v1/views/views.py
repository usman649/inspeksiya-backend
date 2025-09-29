from rest_framework.permissions import AllowAny

from rest_framework.views import APIView

from apps.core.core import APIViewObject
from apps.core.swagger import auto_schema
from apps.core.api.v1.controllers.base import RegionController, CityController
from apps.object.api.v1.serializers.object import RegionSerializer
from apps.object.models import Region


class RegionAPIView(APIView):
    permission_classes = [AllowAny]

    @auto_schema(
        controller_map={200: RegionSerializer},
        tags=["Region"],
        operation_description="Region list",
    )
    def get(self, request, *args, **kwargs):
        return RegionController(request=request).execute()


class RegionCitiesAPIView(APIViewObject):
    permission_classes = [AllowAny]
    model = Region
    lookup_field = "id"

    @auto_schema(
        controller_map={200: CityController},
        tags=["Region"],
        operation_description="Region Cities list",
    )
    def get(self, request, *args, **kwargs):
        return CityController(request=request, region_obj=self.get_object()).execute()
