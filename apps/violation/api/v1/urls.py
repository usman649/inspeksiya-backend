from django.urls import path
from apps.violation.api.v1 import views

urlpatterns = [
    path("", views.ViolationCreateListAPIView.as_view(), name="violation-list-create")
]
