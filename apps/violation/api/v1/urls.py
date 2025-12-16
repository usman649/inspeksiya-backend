from django.urls import path
from apps.violation.api.v1 import views

urlpatterns = [
    path("", views.ViolationCreateListAPIView.as_view(), name="violation-list-create"),
    path(
        "statistics/",
        views.ViolationStatisticsAPIView.as_view(),
        name="violation-statistics",
    ),
    path(
        "<int:id>/",
        views.ViolationUpdateDetailAPIView.as_view(),
        name="violation-update-delete-detail",
    ),
    path(
        "regions/statistics/",
        views.ViolationRegionCountListAPIView.as_view(),
        name="violation-region-count-list",
    ),
    path(
        "type-count/",
        views.ViolationTypeCountListAPIView.as_view(),
        name="violation-type-count",
    ),
    path(
        "operator-violation/",
        views.OperatorViolationListAPIView.as_view(),
        name="operator-violation-list",
    ),
    path(
        "operator-violation/create",
        views.OperatorViolationCreateAPIView.as_view(),
        name="operator-violation-create",
    ),
    path(
        "operator-violation/update/<int:id>/",
        views.OperatorViolationUpdateAPIView.as_view(),
        name="operator-violation-update",
    ),
    path(
        "violation-operator-violation-calendar/",
        views.ViolationOperatorViolationCalendarListAPIView.as_view(),
        name="violation-operator-violation-calendar",
    ),
    path(
        "shaffof/",
        views.ViolationShaffofListAPIView.as_view(),
        name="violation-shaffof-list",
    ),
]
