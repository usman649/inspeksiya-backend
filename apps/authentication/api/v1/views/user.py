from drf_yasg import openapi
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.core import APIViewObject
from apps.authentication.api.v1.controllers.login import (
    UserLoginController,
    UserMeController,
    UserCreateListController,
)
from apps.core.swagger import auto_schema


class UserCreateListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @auto_schema(
        controller_map={201: UserCreateListController},
        tags=["User"],
        operation_description="User Create",
    )
    def post(self, request, *args, **kwargs):
        return UserCreateListController(request=request).execute()

    @auto_schema(
        controller_map={200: UserCreateListController},
        tags=["User"],
        operation_description="User List",
        manual_parameters=[
            openapi.Parameter(
                name="full_name",
                in_=openapi.IN_QUERY,
                description="Filter by full name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="phone_number",
                in_=openapi.IN_QUERY,
                description="Filter by phone number",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="role",
                in_=openapi.IN_QUERY,
                description="Filter by rol",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return UserCreateListController(request=request).execute()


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
