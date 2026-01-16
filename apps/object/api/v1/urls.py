from django.urls import path
from apps.object.api.v1 import views

urlpatterns = [
    path("", views.FacilityListAPIView.as_view(), name="facility-list"),
    path("<int:id>/", views.FacilityCRUDAPIView.as_view(), name="facility-detail"),
    path(
        "<int:id>/organization/",
        views.FacilityOrganizationAPIView.as_view(),
        name="facility-add-organization",
    ),
    path(
        "organization/<int:id>/",
        views.FacilityOrganizationUpdateDeleteAPIView.as_view(),
        name="organization-update-delete",
    ),
    path(
        "<int:id>/files/",
        views.FacilityFileCreateAPIView.as_view(),
        name="facility-file-create",
    ),
    path(
        "files/<int:id>/",
        views.FacilityFileUpdateDeleteAPIView.as_view(),
        name="facility-file-create",
    ),
    path("map/", views.FacilityMapListAPIView.as_view(), name="facility-map-list"),
    path(
        "statistics/", views.ObjectStatisticsAPIView.as_view(), name="object-statistics"
    ),
    path("conclutions/", views.ConclutionListAPIView.as_view(), name="conclution-list"),
    path(
        "conclutions/shaffof/",
        views.ConclutionCreateShaffofAPIView.as_view(),
        name="conclution-shaffof-create",
    ),
    path(
        "sync/",
        views.FacilitySyncCreateUpdateAPIView.as_view(),
        name="facility-sync-create-update",
    ),
    path(
        "application/sync/",
        views.ApplicationSyncCreateUpdateAPIView.as_view(),
        name="application-sync-create-update",
    ),
    path("applications/", views.ApplicationListAPIView.as_view(), name="applications"),
    path(
        "application/<int:id>/",
        views.ApplicationDetailAPIView.as_view(),
        name="application-detail",
    ),
    path(
        "conclutions/<int:id>/",
        views.ConclutionDetailUpdateAPIView.as_view(),
        name="conclution-detail-update",
    ),
    path(
        "conclutions/shaffof/finished/",
        views.ConclutionShaffofFinishedAPIView.as_view(),
        name="conclution-shaffof-finished",
    ),
    path(
        "applications-new-status-count/",
        views.ApplicationNewStatusCountListAPIView.as_view(),
        name="applications-new-status-count",
    ),
    path(
        "statistics/inspectors/",
        views.ConclutionInspectorCountListAPIView.as_view(),
        name="conclution-count-each-inspector",
    ),
    path(
        "statistics/applications/",
        views.ApplicationRegionCountListAPIView.as_view(),
        name="application-count-each-region",
    ),
    path(
        "report/applications-violations",
        views.ReportApplicationViolationExeclAPIView.as_view(),
        name="report-application-violation",
    ),
    path(
        "report/statistics/inspectors/",
        views.ConclutionInspectorCountExcelAPIView.as_view(),
        name="report-conclution-inspector",
    ),
    path(
        "applications-calendar/",
        views.ApplicationCalendarListAPIView.as_view(),
        name="applications-calendar-list",
    ),
    path(
        "conclution/excel/",
        views.ConclutionExcelAPIView.as_view(),
        name="conclution-excel",
    ),
    path(
        "commissioning-application/",
        views.CommissioningApplicationListAPIView.as_view(),
        name="commissioning-application-list",
    ),
    path(
        "commissioning-application/<int:id>/",
        views.CommissioningApplicationDetailAPIView.as_view(),
        name="commissioning-application-detail",
    ),
    path("customer/", views.CustomerListAPIView.as_view(), name="customer-list"),
    path(
        "custom/",
        views.FacilityCustomCreateAPIView.as_view(),
        name="facility-custom-create",
    ),
    path(
        "custom/<int:id>/",
        views.FacilityCustomUpdateDeleteAPIView.as_view(),
        name="facility-custom-update-delete",
    ),
    path(
        "report-page/conclution/",
        views.ConclutionReportPageAPIView.as_view(),
        name="conclution-report-page",
    ),
    path(
        "report-page/conclution/excel",
        views.ConclutionExcelReportPageAPIView.as_view(),
        name="conclution-excel-report-page",
    ),
    path("report-page/application/", views.ApplicationResultView.as_view(), name="report-page-application"),
    path("report-page/excel/", views.ApplicationResultExcelView.as_view(), name="report-page-excel"),
    path("report-page/facility/region/", views.FacilityRegionCountReportPageView.as_view(), name="report-page-facility-region-count"),
    path("report-page/facility/region/excel/", views.FacilityRegionCountReportPageExcelView.as_view(), name="report-page-facility-region-count-excel"),
    path("report-page/facility/violation/", views.FacilityViolationsCountReportPageView.as_view(), name="report-page-facility-violation-count"),
    path("report-page/facility/violation/excel/", views.FacilityViolationsCountReportPageExcelView.as_view(), name="report-page-facility-violation-count-excel"),
]
