from django.urls import path
from apps.authentication.api.v1 import views
from apps.authentication.api.v1.views.contracts import EmploymentContractAPIView

urlpatterns = [
    path("users/", views.UserCreateListAPIView.as_view(), name="users-create-list"),
    path("login/", views.UserLoginAPIView.as_view(), name="login"),
    path("me/", views.UserMeAPIView.as_view(), name="me"),
    path("attendance/", views.AttendanceListView.as_view(), name="attendance"),
    path("contract/", EmploymentContractAPIView.as_view(), name="contract"),
    path(
        "users/<int:id>/",
        views.UserByIDDetailUpdateAPIView.as_view(),
        name="users-detail-update",
    ),
    path(
        "statistics/",
        views.InspektorStatisticsAPIView.as_view(),
        name="inspektor-statistics",
    ),
]
