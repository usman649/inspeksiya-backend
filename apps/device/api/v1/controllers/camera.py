from urllib.request import Request

from rest_framework import status
from rest_framework.response import Response

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController
from apps.device.api.v1.serializers.camera import (
    CameraResponseSerializer,
    CameraCreateUpdateSerializer,
)
from apps.device.models import Camera
from apps.device.api.v1.filters.device_filter import CameraFilter
from rest_framework.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class CameraCreateListController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def post(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        device_no = serializer.data.get("device_no")
        camera = Camera.objects.filter(device_no=device_no).first()
        if camera:
            raise ValidationError(
                detail={"message": _("Camera with this device number already exists")}
            )
        camera = serializer.save()
        return self.get_response_object(
            camera,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )

    def get_queryset(self):
        if self.request.user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return Camera.objects.filter(is_active=True)
        return Camera.objects.filter(
            facility__region=self.request.user.region, is_active=True
        )

    def get(self, *args, **kwargs) -> Response:
        cameras = CameraFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(cameras, context={"request": self.request})


class CameraUpdateDetailDeleteController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def __init__(self, request: Request, camera_obj: Camera):
        super().__init__(request)
        self.camera_obj = camera_obj

    def patch(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, instance=self.camera_obj, partial=True
        )
        serializer.is_valid(raise_exception=True)
        device_no = self.request.data.get("device_no")
        camera = Camera.objects.filter(device_no=device_no).first()
        if camera:
            raise ValidationError(
                detail={"message": _("Camera with this device number already exists")}
            )
        camera_obj = serializer.save()
        return self.get_response_object(camera_obj, context={"request": self.request})

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.camera_obj, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        self.camera_obj.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )
