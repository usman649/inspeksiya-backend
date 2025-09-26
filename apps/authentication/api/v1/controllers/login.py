from drf_yasg.openapi import Response
from rest_framework import status

from apps.authentication.api.v1.business_logic.user_manager import UserManager
from apps.authentication.api.v1.serializers.user import (
    UserLoginSerializer,
    TokenSerializer,
    UserGetSerializer,
)
from apps.core.controllers import BaseController


class UserLoginController(BaseController):
    serializer_class = UserLoginSerializer
    response_serializer_class = TokenSerializer

    def _execute(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token = UserManager.get_tokens_for_user(user)
        return self.get_response_object(
            token, status_code=status.HTTP_200_OK, context={"request": self.request}
        )


class UserMeController(BaseController):
    response_serializer_class = UserGetSerializer

    def _execute(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.request.user,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )
