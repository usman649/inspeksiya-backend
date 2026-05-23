from rest_framework.response import Response

from apps.core.controllers import BaseController
from apps.device.models import Camera, CameraVPN
from apps.object.api.v1.serializers.object import (
    FacilityMapSerializer,
)
from apps.object.models import Facility
from apps.authentication.models import User
from apps.object.api.v1.filters.object_filter import FacilityMapFilter
from apps.device.api.v1.filters.device_filter import CameraMapFilter
from apps.device.api.v1.filters.camera import CameraVPNMapFilter
from django.db.models import Case, When, Count, Q, Sum, IntegerField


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
                    facility_application_type=Facility.FacilityApplicationType.FACILITY,
                    is_shaffof=True,
                ).annotate(
                    camera_count=Count("cameras", filter=Q(cameras__is_active=True, cameras__channel__gt=0)),
                    camera_vpn_url_count=Count(
                        "cameras_vpn_facility__camera_vpn_urls",
                        filter=Q(
                            cameras_vpn_facility__is_active=True,
                        ),
                        distinct=True,
                    ),
                    has_camera=Case(
                        When(
                            Q(camera_count__gt=0) | Q(camera_vpn_url_count__gt=0),
                            then=True,
                        ),
                        default=False,
                    ),
                    facility_camera_count=Case(
                        When(
                            Q(camera_count__gt=0) | Q(camera_vpn_url_count__gt=0),
                            then=1,
                        ),
                        default=0,
                        output_field=IntegerField(),
                    ),
                ),
                Camera.objects.filter(is_active=True),
                CameraVPN.objects.filter(is_active=True),
            )
        return (
            Facility.objects.filter(
                facility_application_type=Facility.FacilityApplicationType.FACILITY,
                is_shaffof=True,
            )
            .filter(region=user.region)
            .annotate(
                camera_count=Count("cameras", filter=Q(cameras__is_active=True)),
                camera_vpn_url_count=Count(
                    "cameras_vpn_facility__camera_vpn_urls",
                    filter=Q(
                        cameras_vpn_facility__is_active=True,
                    ),
                    distinct=True,
                ),
                has_camera=Case(
                    When(
                        Q(camera_count__gt=0) | Q(camera_vpn_url_count__gt=0),
                        then=True,
                    ),
                    default=False,
                ),
                facility_camera_count=Case(
                    When(
                        Q(camera_count__gt=0) | Q(camera_vpn_url_count__gt=0),
                        then=1,
                    ),
                    default=0,
                    output_field=IntegerField(),
                ),
            ),
            Camera.objects.filter(facility__region=user.region, is_active=True),
            CameraVPN.objects.filter(facility__region=user.region, is_active=True),
        )

    def _execute(self, *args, **kwargs) -> Response:
        facility_objects, camera_objects, camera_vpn_objects = self.get_queryset()
        filterset_facility = FacilityMapFilter(
            self.request.query_params, queryset=facility_objects
        ).qs
        filterset_camera = CameraMapFilter(
            self.request.query_params, queryset=camera_objects
        ).qs
        filterset_camera_vpn = CameraVPNMapFilter(
            self.request.query_params, queryset=camera_vpn_objects
        ).qs

        total_channels = sum(camera.channel or 0 for camera in filterset_camera)
        total_facilities = sum(
            facility.facility_camera_count or 0 for facility in filterset_facility
        )
        total_vpn_urls = (
            filterset_camera_vpn
            .annotate(url_count=Count("camera_vpn_urls"))
            .aggregate(total=Sum("url_count"))["total"] or 0
        )

        return Response(
            data={
                "data": self.response_serializer_class(
                    filterset_facility, many=True, context={"request": self.request}
                ).data,
                "statistics": {
                    "total": len(filterset_facility),
                    "camera_quantity": total_channels + total_vpn_urls,
                    "facility_camera_count": total_facilities,
                },
            }
        )
