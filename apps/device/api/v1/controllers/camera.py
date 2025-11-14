from urllib.request import Request

from django.db.models import Prefetch
from rest_framework import status
from rest_framework.response import Response

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.device.api.v1.serializers.camera import (
    CameraResponseSerializer,
    CameraCreateUpdateSerializer, ImageSerializer,
)
from apps.device.models import Camera, Image
from apps.device.api.v1.filters.device_filter import ImageCameraFilter


class CameraCreateListController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def post(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        camera = serializer.save()
        return self.get_response_object(
            camera,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )

    def get(self, *args, **kwargs) -> Response:
        if self.request.user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            cameras = Camera.objects.all()
        else:
            cameras = Camera.objects.filter(
                facility__city__region=self.request.user.region
            )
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


class ImageListController(BaseController):
    response_serializer_class = ImageSerializer

    def get_queryset(self):
        images = Image.objects.all()
        return images

    def _execute(self, *args, **kwargs):
        images = ImageCameraFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(images, context={"request": self.request})



