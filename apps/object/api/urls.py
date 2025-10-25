from django.urls import include, path

urlpatterns = [
    path(
        "v1/facilities/",
        include(
            ("apps.object.api.v1.urls", "facilities"),
            namespace="facilities",
        ),
    ),
]
