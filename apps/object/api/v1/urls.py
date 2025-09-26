from django.urls import path
from apps.object.api.v1 import views


urlpatterns = [
    path("", views.BuildingListAPIView.as_view(), name="building-list"),
    path("<int:id>/", views.BuildingDetailAPIView.as_view(), name="building-detail"),
]
