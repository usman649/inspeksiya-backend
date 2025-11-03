from rest_framework import status

from apps.core.exceptions import BaseAPIException


class CameraAlreadyExistsException(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Camera already exists"
    default_message_key = "camera_already_exists"
