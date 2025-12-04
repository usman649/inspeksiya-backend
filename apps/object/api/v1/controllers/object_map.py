from rest_framework.response import Response
from django.db.models import Sum

from apps.core.controllers import BaseController
from apps.device.models import Camera
from apps.object.api.v1.serializers.object import (
    FacilityMapSerializer,
)
from apps.object.models import Facility
from apps.authentication.models import User
from apps.object.api.v1.filters.object_filter import FacilityMapFilter
from apps.device.api.v1.filters.device_filter import CameraMapFilter


class FacilityMapController(BaseController):
    response_serializer_class = FacilityMapSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return (
                Facility.objects.filter(
                    facility_application_type=Facility.FacilityApplicationType.FACILITY
                ),
                Camera.objects.all(),
            )
        return Facility.objects.filter(
            facility_application_type=Facility.FacilityApplicationType.FACILITY
        ).filter(region=user.region), Camera.objects.filter(
            facility__region=user.region
        )

    def _execute(self, *args, **kwargs) -> Response:
        facility_objects, camera_objects = self.get_queryset()
        filterset_facility = FacilityMapFilter(
            self.request.query_params, queryset=facility_objects
        ).qs
        filterset_camera = CameraMapFilter(
            self.request.query_params, queryset=camera_objects
        ).qs

        total_channels = filterset_camera.aggregate(Sum("channel"))["channel__sum"] or 0

        return Response(
            data={
                "data": self.response_serializer_class(
                    filterset_facility, many=True, context={"request": self.request}
                ).data,
                "statistics": {
                    "total": len(filterset_facility),
                    "camera_quantity": total_channels,
                },
            }
        )
