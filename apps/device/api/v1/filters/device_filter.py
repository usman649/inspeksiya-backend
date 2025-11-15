import django_filters

from apps.device.models import Camera


class CameraMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__city__region__id")

    class Meta:
        model = Camera
        fields = ["region"]


class CameraFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    facility_name = django_filters.CharFilter(
        field_name="facility__name", lookup_expr="icontains"
    )
    task_id = django_filters.CharFilter(
        field_name="facility__task_id", lookup_expr="icontains"
    )
    device_no = django_filters.CharFilter(
        field_name="device_no", lookup_expr="icontains"
    )
    region = django_filters.NumberFilter(field_name="facility__region__id")
    facility_id = django_filters.NumberFilter(field_name="facility__id")

    class Meta:
        model = Camera
        fields = [
            "name",
            "facility_name",
            "task_id",
            "device_no",
            "region",
            "facility_id",
        ]
