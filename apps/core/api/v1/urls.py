from django.urls import path
from apps.core.api.v1 import views

urlpatterns = [
    path("regions/", views.RegionAPIView.as_view(), name="regions"),
    path(
        "regions/<int:id>/cities/",
        views.RegionCitiesAPIView.as_view(),
        name="regions-cities",
    ),
    path("events/", views.EventCreateUpdateAPIView.as_view(), name="events"),
    path(
        "events/<int:id>/",
        views.EventUpdateDeleteAPIView.as_view(),
        name="events-update",
    ),
    path("log/", views.LogListAPIView.as_view(), name="log-list"),
]
