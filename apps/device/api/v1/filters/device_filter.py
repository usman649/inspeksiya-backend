import django_filters

from apps.device.models import Camera


class CameraMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__city__region__id")

    class Meta:
        model = Camera
        fields = ["region"]


class ImageCameraFilter(django_filters.FilterSet):
    camera_id = django_filters.NumberFilter(field_name="camera__id")

    class Meta:
        model = Camera
        fields = ["camera_id"]