from django.urls import path
from apps.object.api.v1 import views


urlpatterns = [
    path("", views.FacilityListAPIView.as_view(), name="facility-list"),
    path("<int:id>/", views.FacilityCRUDAPIView.as_view(), name="facility-detail"),
]
