from django.urls import path
from apps.core.api.v1 import views

urlpatterns = [
    path("regions/", views.RegionAPIView.as_view(), name="regions"),
    path(
        "regions/<int:id>/cities/",
        views.RegionCitiesAPIView.as_view(),
        name="regions-cities",
    ),
]
