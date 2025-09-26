from django.urls import include, path

urlpatterns = [
    path(
        "v1/buildings/",
        include(
            ("apps.object.api.v1.urls", "buildings"),
            namespace="buildings",
        ),
    ),
]
