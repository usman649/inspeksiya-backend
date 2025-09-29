from requests import Response
from rest_framework import status

from apps.core.controllers.controllers import BaseController
from apps.object.api.v1.serializers.object import RegionSerializer, CitySerializer
from apps.object.models import Region, City


class RegionController(BaseController):
    response_serializer_class = RegionSerializer

    def _execute(self, *args, **kwargs) -> Response:
        regions = Region.objects.all()
        return self.get_response(regions, many=True, status_code=status.HTTP_200_OK)


class CityController(BaseController):
    response_serializer_class = CitySerializer

    def __init__(self, request, region_obj: Region):
        super().__init__(request)
        self.region_obj = region_obj

    def _execute(self, *args, **kwargs) -> Response:
        city = City.objects.filter(region=self.region_obj)
        return self.get_response(city, many=True, status_code=status.HTTP_200_OK)
