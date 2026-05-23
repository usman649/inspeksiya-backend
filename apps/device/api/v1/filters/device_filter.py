import django_filters
from django.db.models import Q

from apps.device.models import Camera, BodyCamera


class CameraMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__region__id")

    class Meta:
        model = Camera
        fields = ["region"]


class CameraFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    region = django_filters.NumberFilter(field_name="facility__region__id")
    facility_id = django_filters.NumberFilter(field_name="facility__id")

    class Meta:
        model = Camera
        fields = [
            "search",
            "region",
            "facility_id",
        ]

    def search_filter(self, queryset, name, value):
        filters = (
            Q(name__icontains=value)
            | Q(facility__name__icontains=value)
            | Q(device_no__icontains=value)
        )

        if value.isdigit():
            filters |= Q(facility__task_id=value)

        return queryset.filter(filters)


class BodyCameraFilter(django_filters.FilterSet):
    search = django_filters.NumberFilter(method="search_filter")
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    body_camera_type = django_filters.ChoiceFilter(
        field_name="body_camera_type", choices=BodyCamera.BodyCameraType.choices
    )
    region = django_filters.NumberFilter(field_name="inspector__region__id")

    class Meta:
        model = BodyCamera
        fields = ["inspector", "body_camera_type", "region"]

    def search_filter(self, queryset, name, value):
        return queryset.filter(device_no=value)
