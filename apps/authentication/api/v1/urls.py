from django.urls import path
from apps.authentication.api.v1 import views

urlpatterns = [
    path("users/", views.UserCreateListAPIView.as_view(), name="users-create-list"),
    path("login/", views.UserLoginAPIView.as_view(), name="login"),
    path("me/", views.UserMeAPIView.as_view(), name="me"),
    path("attendance/", views.AttendanceListView.as_view(), name="attendance"),
    path("contracts/", views.EmploymentContractListAPIView.as_view(), name="contract"),
    path(
        "contracts/<int:id>/",
        views.EmploymentContractUpdateDetailsAPIView.as_view(),
        name="contract-update-details",
    ),
    path(
        "documents/",
        views.UniversalDocumentCreateListAPIView.as_view(),
        name="document",
    ),
    path(
        "documents/<int:id>/",
        views.UniversalDocumentUpdateDetailsAPIView.as_view(),
        name="document-update",
    ),
    path(
        "users/<int:id>/",
        views.UserByIDDetailUpdateDeleteAPIView.as_view(),
        name="users-detail-update-delete",
    ),
    path(
        "statistics/",
        views.InspektorStatisticsAPIView.as_view(),
        name="inspektor-statistics",
    ),
]
