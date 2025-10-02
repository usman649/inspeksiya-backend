from rest_framework.response import Response

from apps.core.controllers import BaseController
from apps.object.api.v1.filters.object_filter import FacilityFilter
from apps.object.api.v1.serializers.object import (
    FacilityMapSerializer,
)
from apps.object.models import Facility


class FacilityMapController(BaseController):
    response_serializer_class = FacilityMapSerializer

    def _execute(self, *args, **kwargs) -> Response:
        facility_objects = (
            Facility.objects.all()
            .select_related("inspector", "city", "inspector__inspector_body_cam")
            .prefetch_related("files", "facility_status", "responsible_organizations")
        )
        filterset = FacilityFilter(self.request.query_params, queryset=facility_objects)
        facility_objects = filterset.qs
        return self.get_response(
            facility_objects, context={"request": self.request}, many=True
        )
