from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.core import APIViewObject
from apps.authentication.api.v1.controllers.login import (
    UserLoginController,
    UserMeController,
)
from apps.core.swagger import auto_schema


class UserLoginAPIView(APIView):
    permission_classes = [AllowAny]

    @auto_schema(
        {200: UserLoginController}, tags=["User"], operation_description="Login"
    )
    def post(self, *args, **kwargs) -> Response:
        return UserLoginController(request=self.request).execute()


class UserMeAPIView(APIViewObject):
    permission_classes = [IsAuthenticated]

    @auto_schema({200: UserMeController}, tags=["User"], operation_description="Me")
    def get(self, *args, **kwargs) -> Response:
        return UserMeController(request=self.request).execute()
