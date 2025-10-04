from django.urls import path, include


urlpatterns = [
    path(
        "v1/violations/",
        include(("apps.violation.api.v1.urls", "violations"), namespace="violations"),
    )
]
