from django.urls import include, path

urlpatterns = [
    path(
        "v1/devices/",
        include(
            ("apps.device.api.v1.urls", "device"),
            namespace="device",
        ),
    ),
]
