from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models.functions import Coalesce
from django.db.models import Count, F, Q
from io import BytesIO
from openpyxl import Workbook
from django.http import HttpResponse
from apps.authentication.api.v1.filters.user_filter import UserFilter
from rest_framework import status
from rest_framework.response import Response

from apps.authentication.api.v1.business_logic.user_manager import UserManager
from apps.authentication.api.v1.serializers.user import (
    UserLoginSerializer,
    TokenSerializer,
    UserGetSerializer,
    UserSelfUpdateSerializer,
    InspectorQuantitySerializer,
    UserAdditionalInformationSerializer,
    UserSerializerCreateUpdateWithoutShaffof,
    MeSerializer,
    UserResultSerializer,
)
from apps.authentication.models import User
from apps.core.controllers import BaseController, BaseCRUDController
from apps.core.models import Log
from apps.core.utils import make_payload_values_for_update, save_log
from apps.object.models import Region, City


class InspektorStatisticsController(BaseController):
    response_serializer_class = InspectorQuantitySerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_HR]:

            inspector_count = (
                User.objects.filter(role="inspector", is_active=True)
                .select_related("region", "city")
                .count()
            )
        else:
            inspector_count = (
                User.objects.filter(
                    role="inspector", region=user.region, is_active=True
                )
                .select_related("region", "city")
                .count()
            )
        return inspector_count

    def _execute(self, *args, **kwargs):
        inspektor_quantity = self.get_queryset()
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


class UserByIDADetailUpdateDeleteController(BaseCRUDController):
    response_serializer_class = UserGetSerializer
    serializer_class = UserSerializerCreateUpdateWithoutShaffof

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
        old_serializer_data = self.serializer_class(self.user_obj).data
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.user_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        user_obj = serializer.save()

        payload = {
            "id": user_obj.id,
            "values": make_payload_values_for_update(old_serializer_data, serializer.data)
        }
        save_log(user=self.request.user.id, log_type=Log.LogType.USER, method=Log.Method.PATCH,
                 action=Log.Action.UPDATE, payload=payload)

        return self.get_response_object(
            user_obj, status_code=status.HTTP_200_OK, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        user_id = self.user_obj.id
        current_user = self.request.user

        if not user_id:
            return Response(
                {"message": "user_id is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        allowed_deletable_roles = {
            User.UserRoles.SUPERADMIN: {
                User.UserRoles.REPUBLIC_HR,
                User.UserRoles.REPUBLIC_OPERATOR,
                User.UserRoles.REPUBLIC_COMPLAINANT,
                User.UserRoles.HR,
                User.UserRoles.COMPLAINANT,
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
            },
            User.UserRoles.REPUBLIC_HR: {
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
                User.UserRoles.HR,
                User.UserRoles.COMPLAINANT,
            },
            User.UserRoles.REPUBLIC_OPERATOR: {
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
                User.UserRoles.COMPLAINANT,
            },
            User.UserRoles.OPERATOR: {User.UserRoles.INSPECTOR},
            User.UserRoles.HR: {User.UserRoles.OPERATOR, User.UserRoles.INSPECTOR},
            User.UserRoles.INSPECTOR: set(),
        }

        target_user = User.objects.filter(id=user_id).first()
        if not target_user:
            return Response(
                {"message": "self_delete"}, status=status.HTTP_404_NOT_FOUND
            )

        if target_user.role not in allowed_deletable_roles.get(
                current_user.role, set()
        ):
            return Response(
                {"message": "not_access"}, status=status.HTTP_405_METHOD_NOT_ALLOWED
            )

        allowed_region_roles = {
            User.UserRoles.OPERATOR: {User.UserRoles.INSPECTOR},
            User.UserRoles.HR: {User.UserRoles.OPERATOR, User.UserRoles.INSPECTOR},
        }
        allowed_targets = allowed_region_roles.get(current_user.role, set())
        if (
                target_user.role in allowed_targets
                and target_user.region != current_user.region
        ):
            return Response(
                {"message": "not_belong_to_delete"},
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )

        target_user.delete()
        user_data = self.serializer_class(target_user).data
        user_data['id'] = user_id
        del user_data['password']
        payload = {
            "data": user_data
        }
        save_log(user=self.request.user.id, log_type=Log.LogType.USER, method=Log.Method.DELETE,
                 action=Log.Action.DELETE, payload=payload)

        return self.get_response_object(
            status_code=status.HTTP_204_NO_CONTENT,
            context={"request": self.request},
        )


class UserMeDetailController(BaseCRUDController):
    response_serializer_class = UserGetSerializer
    serializer_class = MeSerializer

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
        old = self.serializer_class(self.request.user).data
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.request.user,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        update_user = serializer.save()

        new = serializer.data
        values = make_payload_values_for_update(old, new)
        for item in values:
            if item["field_name"] == "password":
                item["old"] = "***"
                item["new"] = "***"
            break

        payload = {"values": values}
        save_log(user=self.request.user.id, log_type=Log.LogType.USER, method=Log.Method.PATCH,
                 action=Log.Action.UPDATE, payload=payload)

        return self.get_response_object(
            update_user,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )


class UserCreateListController(BaseCRUDController):
    response_serializer_class = UserGetSerializer
    serializer_class = UserSerializerCreateUpdateWithoutShaffof

    def _create_additional_info(self, user: User, additional_data: dict) -> None:
        additional_data["user"] = user.id
        serializer = UserAdditionalInformationSerializer(
            data=additional_data,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

    def _get_user_queryset(self):
        user = self.request.user

        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            queryset = User.objects.select_related("region", "city").prefetch_related(
                "user_additional_informations"
            )
        else:
            queryset = (
                User.objects.select_related("region", "city")
                .prefetch_related("user_additional_informations")
                .filter(region=user.region)
            )

        filterset = UserFilter(self.request.query_params, queryset=queryset)
        return filterset.qs

    def post(self, *args, **kwargs) -> Response:
        data = self.request.data
        additional_data = data.pop("additional_info", None)
        serializer = self.serializer_class(data=data, context={"request": self.request})
        serializer.is_valid(raise_exception=True)
        if self.request.user.get_role() != User.UserRoles.SUPERADMIN:
            user = serializer.save(region=self.request.user.region)
        else:
            user = serializer.save()

        data = serializer.data
        if data.get('password'):
            del data['password']
        payload = {"data": data}
        if additional_data:
            self._create_additional_info(user, additional_data)
            payload['data']['additional_info'] = additional_data

        save_log(user=self.request.user.id, log_type=Log.LogType.USER, method=Log.Method.POST, action=Log.Action.ADD,
                 payload=payload)

        return self.get_response_object(
            user, status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )

    def get(self, *args, **kwargs) -> Response:
        users = self._get_user_queryset()
        current_user = self.request.user

        user_filter = {
            User.UserRoles.SUPERADMIN: {
                User.UserRoles.REPUBLIC_HR,
                User.UserRoles.REPUBLIC_OPERATOR,
                User.UserRoles.REPUBLIC_COMPLAINANT,
                User.UserRoles.REPUBLIC_INSPECTOR,
                User.UserRoles.HR,
                User.UserRoles.COMPLAINANT,
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
            },
            User.UserRoles.REPUBLIC_HR: {
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
                User.UserRoles.HR,
                User.UserRoles.COMPLAINANT,
                User.UserRoles.REPUBLIC_OPERATOR,
                User.UserRoles.REPUBLIC_INSPECTOR,
                User.UserRoles.REPUBLIC_COMPLAINANT,
            },
            User.UserRoles.REPUBLIC_OPERATOR: {
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
                User.UserRoles.COMPLAINANT,
                User.UserRoles.REPUBLIC_COMPLAINANT,
                User.UserRoles.REPUBLIC_INSPECTOR,
            },
            User.UserRoles.OPERATOR: {
                User.UserRoles.INSPECTOR,
                User.UserRoles.COMPLAINANT,
            },
            User.UserRoles.HR: {
                User.UserRoles.OPERATOR,
                User.UserRoles.INSPECTOR,
                User.UserRoles.COMPLAINANT,
            },
        }

        if current_user.role not in user_filter:
            raise ValueError(status.HTTP_405_METHOD_NOT_ALLOWED)

        allowed_roles = user_filter[current_user.role]
        users = users.filter(role__in=allowed_roles)

        users = users.exclude(id=current_user.id)

        return self.get_paginated_response(users, context={"request": self.request})


class UserResultController(BaseController):
    response_serializer_class = UserResultSerializer

    def get_user_region(self, user, region_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return []

        all_status = User.UserRoles.values
        dynamic_annotations = {
            status.lower(): Count(
                "user_region",
                filter=Q(
                    user_region__role=status,
                ),
            )
            for status in all_status
        }
        return (
            Region.objects.all()
            .annotate(
                total=Count(
                    "user_region",
                ),
                **dynamic_annotations,
            )
            .values("region_choices", "total", *dynamic_annotations.keys())
        )

    def get_user_city(self, user, region_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)
        all_statuses = User.UserRoles.values

        dynamic_annotations = {
            status.lower(): Count(
                "user_city",
                filter=Q(
                    user_city__role=status),
            )
            for status in all_statuses
        }
        return queryset.annotate(
            total=Count("user_city"),
            **dynamic_annotations,
        ).values("name", "total", *dynamic_annotations.keys())






    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")
        if region_id:
            return self.get_user_city(user=user, region_id=region_id)
        return self.get_user_region(user=user, region_id=region_id)

    def _execute(self, *args, **kwargs):
        user = self.get_queryset()
        return self.get_response(
            user, many=True, context={"request": self.request}
        )


class UserResultExcelController(UserResultController):

    def _execute(self, *args, **kwargs):
        data = self.get_queryset()
        region_id = self.request.query_params.get("region")

        wb = Workbook()
        ws = wb.active
        ws.title = "Users Report"

        ws.append([
            "Name",
            "Super Admin",
            "HR",
            "Republic HR",
            "Operator",
            "Republic Operator",
            "Inspector",
            "Republic Inspector",
            "Complainant",
            "Republic Complainant",
            "Total",
        ])

        for item in data:
            ws.append([
                item.get("name") or item.get("region_choices", "-"),
                item.get("super_admin", 0),
                item.get("hr", 0),
                item.get("republic_hr", 0),
                item.get("operator", 0),
                item.get("republic_operator", 0),
                item.get("inspector", 0),
                item.get("republic_inspector", 0),
                item.get("complainant", 0),
                item.get("republic_complainant", 0),
                item.get("total", 0),
            ])

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="users_report.xlsx"'

        return response
