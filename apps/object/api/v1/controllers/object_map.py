from rest_framework.response import Response

from apps.core.controllers import BaseController
from apps.object.api.v1.serializers.object import (
    FacilityMapSerializer,
)
from apps.object.models import Facility


class FacilityMapController(BaseController):
    response_serializer_class = FacilityMapSerializer

    def _execute(self, *args, **kwargs) -> Response:
        facility_objects = Facility.objects.only(
            "id",
            "name",
            "latitude",
            "longitude",
        )
        return self.get_response(
            facility_objects, context={"request": self.request}, many=True
        )
