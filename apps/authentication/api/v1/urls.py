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

    path("report-page/user/count/",
         views.UserRoleCountView.as_view(),
         name="report-page-user-count"),
    path("report-page/user/excel/",
         views.UserRoleExcelView.as_view(),
         name="report-page-user-excel"),

    path("report-page/operator-violation/count/",
         views.OperatorViolationsView.as_view(),
         name="report-page-operator-count-violations"),
    path("report-page/operator-violation/count/excel/",
         views.OperatorViolationsExcelView.as_view(),
         name="report-page-operator-count-violations-excel"),

    path("report-page/inspector/facility/",
         views.InspectorFacilityView.as_view(),
         name="report-page-inspector-facility"),

    path("report-page/inspector/facility/excel/",
         views.InspectorFacilityExcelView.as_view(),
         name="report-page-inspector-facility-excel"),

    path("report-page/user/conclusion/",
         views.UserConclusionView.as_view(),
         name="report-page-user-conclusion"),
    path("report-page/user/conclusion/excel/",
         views.UserConclusionExcelView.as_view(),
         name="report-page-user-conclusion-excel"),

]
