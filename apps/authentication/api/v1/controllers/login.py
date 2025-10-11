from apps.authentication.api.v1.filters.user_filter import UserFilter
from drf_yasg.openapi import Response
from rest_framework import status

from apps.authentication.api.v1.business_logic.user_manager import UserManager
from apps.authentication.api.v1.serializers.user import (
    UserLoginSerializer,
    TokenSerializer,
    UserGetSerializer,
    UserSerializerCreateUpdate,
    UserSelfUpdateSerializer,
    InspectorQuantitySerializer,
    UserAdditionalInformationSerializer,
)
from apps.authentication.models import User
from apps.core.controllers import BaseController, BaseCRUDController


class InspektorStatisticsController(BaseController):
    response_serializer_class = InspectorQuantitySerializer

    def _execute(self, *args, **kwargs):
        inspektor_quantity = User.objects.filter(role="inspector").count()
        return self.get_response_object(
            obj={"inspektor_quantity": inspektor_quantity},
            context={"request": self.request},
        )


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


class UserByIDADetailUpdateController(BaseCRUDController):
    response_serializer_class = UserGetSerializer
    serializer_class = UserSerializerCreateUpdate

    def __init__(self, request, user_obj: User):
        super().__init__(request)
        self.user_obj = user_obj

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.user_obj,
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.user_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        user_obj = serializer.save()
        return self.get_response_object(
            user_obj, status_code=status.HTTP_200_OK, context={"request": self.request}
        )


class UserMeController(BaseCRUDController):
    response_serializer_class = UserGetSerializer
    serializer_class = UserSelfUpdateSerializer

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.request.user,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.request.user,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        update_user = serializer.save()
        return self.get_response_object(
            update_user,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )


class UserCreateListController(BaseCRUDController):
    response_serializer_class = UserGetSerializer
    serializer_class = UserSerializerCreateUpdate

    def post(self, *args, **kwargs) -> Response:
        data = self.request.data
        additional_data = data.pop("additional_info", None)
        serializer = self.serializer_class(data=data, context={"request": self.request})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        if additional_data:
            additional_data["user"] = user.id
            additional_info_serializer = UserAdditionalInformationSerializer(
                data=additional_data, context={"request": self.request}
            )
            additional_info_serializer.is_valid(raise_exception=True)
            additional_info_serializer.save()

        return self.get_response_object(
            user, status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )

    def get(self, *args, **kwargs) -> Response:
        users = User.objects.all()
        filterset = UserFilter(self.request.query_params, queryset=users)
        users = filterset.qs

        return self.get_paginated_response(users, context={"request": self.request})
