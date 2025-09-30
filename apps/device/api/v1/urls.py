from django.urls import path
from apps.device.api.v1 import views


urlpatterns = [
    path("", views.BodyCameraListAPIView.as_view(), name="body-camera-list"),
    path("stream/", views.BodyCameraCRUDAPIVIew.as_view(), name="body-camera-crud"),
]
