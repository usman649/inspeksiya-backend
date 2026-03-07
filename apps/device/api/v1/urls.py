from django.urls import path
from apps.device.api.v1 import views


urlpatterns = [
    path("", views.BodyCameraListAPIView.as_view(), name="body-camera-list"),
    path("stream/", views.BodyCameraStreamAPIView.as_view(), name="body-camera-stream"),
    path(
        "tracking/",
        views.BodyCameraTrackingAPIView.as_view(),
        name="body-camera-tracking",
    ),
    path(
        "body-camera/statistics/",
        views.BodyCameraStatisticsAPIView.as_view(),
        name="body-camera-statistics",
    ),
    path(
        "camera/statistics/",
        views.CameraStatisticsAPIView.as_view(),
        name="camera-statistics",
    ),
    path(
        "body-camera/<int:id>/",
        views.BodyCameraDetailAPIView.as_view(),
        name="body-camera-detail",
    ),
    path("cameras/", views.CameraCreateListAPIView.as_view(), name="camera-creat-list"),
    path(
        "cameras/<int:id>/",
        views.CameraUpdateDetailDeleteAPIView.as_view(),
        name="camera-update-detail-delete",
    ),
    path(
        "tablet/",
        views.TabletCreateUpdateAPIView.as_view(),
        name="tablet-create",
    ),
    path(
        "body-camera-attach/",
        views.BodyCameraAttachAPIView.as_view(),
        name="body-camera-attach",
    ),
    path(
        "body-camera-detach/",
        views.BodyCameraDetachAPIView.as_view(),
        name="body-camera-detach",
    ),
    path("body-camera/list/", views.BodyCameraAPIView.as_view(), name="body-camera"),
    path(
        "tablet-data/", views.TabletDataListAPIView.as_view(), name="tablet-data-list"
    ),
    path(
        "tablet-data/create",
        views.TabletDataCreateAPIView.as_view(),
        name="tablet-data-create",
    ),
    path(
        "body-camera/sync/",
        views.BodyCameraSyncAPIView.as_view(),
        name="body-camera-sync",
    ),
    path("camera-vpn/", views.CameraVPNListAPIView.as_view(), name="camera-vpn-list"),
    path(
        "camera-vpn/create",
        views.CameraVPNCreateAPIVIew.as_view(),
        name="camera-vpn-create",
    ),
    path(
        "camera-vpn/<int:id>/",
        views.CameraVPNUpdateDetailAPIView.as_view(),
        name="camera-vpn-update",
    ),
    path(
        "camera-vpn-url/",
        views.CameraVPNUrlCreateAPIView.as_view(),
        name="camera-vpn-url-create",
    ),
    path(
        "camera-vpn-url/<int:id>/",
        views.CameraVPNUrlUpdateAPIView.as_view(),
        name="camera-vpn-url-update",
    ),
    path(
        "camera-vpn-url/<int:id>/delete/",
        views.CameraVPNUrlDeleteAPIView.as_view(),
        name="camera-vpn-url-delete",
    ),
    path(
        "camera-vpn/statistics/",
        views.CameraVPNStatisticsAPIView.as_view(),
        name="camera-vpn-statistics"
    ),
    path(
        "camera-and-camera-vpn/statistics",
        views.CameraAndCameraVPNStatisticsAPIView.as_view(),
        name="camera-and-camera-vpn-statistics",
    ),
    path(
        "camera-vpn/urls/",
        views.CameraVPNUrlListAPIView.as_view(),
        name="camera-vpn-url-list"
    ),
    path(
        "camera-vpn/operator/",
        views.CameraVPNOperatorCreateAPIView.as_view(),
        name="camera-vpn-operator-create"
    ),
    path('camera-vpn/status/statistics/',
         views.CameraVPNUrlActiveAPIView.as_view(),
         name='camera-vpn-url-active'
    ),
    path('camera-vpn/region/statistics/',
         views.CameraVpnUrlStatisticAPIView.as_view(),
         name='camera-vpn-url-statistics'
    ),
]
