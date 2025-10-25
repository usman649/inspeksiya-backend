from rest_framework.response import Response

from apps.core.controllers import BaseController
from apps.object.api.v1.serializers.object import (
    FacilityMapSerializer,
)
from apps.object.models import Facility
from apps.object.api.v1.filters.object_filter import FacilityMapFilter


class FacilityMapController(BaseController):
    response_serializer_class = FacilityMapSerializer

    def _execute(self, *args, **kwargs) -> Response:
        facility_objects = Facility.objects.all()
        filterset = FacilityMapFilter(
            self.request.query_params, queryset=facility_objects
        ).qs
        return Response(
            data={
                "data": self.response_serializer_class(
                    filterset, many=True, context={"request": self.request}
                ).data,
                "statistics": {"total": len(facility_objects), "camera_quantity": 1000},
            }
        )
