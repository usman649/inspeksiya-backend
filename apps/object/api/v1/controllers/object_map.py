from rest_framework.response import Response

from apps.core.controllers import BaseController
from apps.object.api.v1.filters.object_filter import FacilityFilter
from apps.object.api.v1.serializers.object import FacilityShortSerializer
from apps.object.models import Facility


class FacilityMapController(BaseController):
    response_serializer_class = FacilityShortSerializer

    def _execute(self, *args, **kwargs) -> Response:
        facility_objects = Facility.objects.all()
        filterset = FacilityFilter(self.request.query_params, queryset=facility_objects)
        facility_objects = filterset.qs
        return self.get_response(
            facility_objects, context={"request": self.request}, many=True
        )
