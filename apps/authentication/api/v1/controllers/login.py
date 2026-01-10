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
    OperatorViolationsSerializer, InspectorFacilitySerializer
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

    def get_user_region(self, user):
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            queryset = Region.objects.all()
        else:
            queryset = Region.objects.filter(id=user.region_id)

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
            queryset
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
        return self.get_user_region(user=user)

    def _execute(self, *args, **kwargs):
        users = self.get_queryset()
        return self.get_response(
            users, many=True, context={"request": self.request}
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


class OperatorViolationsController(BaseController):
    response_serializer_class = OperatorViolationsSerializer

    def get_user_violations(self, user):
        if user.role not in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            queryset = User.objects.all()
        else:
            queryset = User.objects.filter(role=User.UserRoles.OPERATOR)

        return (
            queryset.annotate(
                region_choices=F("region__region_choices"),
                region_name = F("region__name"),
                ai_violation=Count(
                    "inspector_violation",

                ),
                operator_violation=Count(
                    "inspector_operator_violation",
                ),

            )
            .values(
                "id",
                "full_name",
                "region_choices",
                "region_name",
                "ai_violation",
                "operator_violation",
            )
        )

    def get_user_violation_region(self, user, region_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(region_id) != str(user.region_id):
                return []
        queryset = User.objects.filter(region_id=region_id, role=User.UserRoles.OPERATOR)
        return (
            queryset.annotate(
                region_choices=F("region__region_choices"),
                name=F("city__name"),
                ai_violation=Count(
                    "inspector_violation",
                ),
                operator_violation=Count(
                    "inspector_operator_violation",
                ),

            )
            .values(
                "id",
                "full_name",
                "name",
                "ai_violation",
                "operator_violation",
            )
        )

    def get_user_violation_city(self, user, city_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(city_id) != str(user.region_id):
                return []
        queryset = User.objects.filter(city=city_id, role=User.UserRoles.OPERATOR)
        return (
            queryset.annotate(
                region_choices=F("region__region_choices"),
                name=F("city__name"),
                ai_violation=Count(
                    "inspector_violation",
                ),
                operator_violation=Count(
                    "inspector_operator_violation",
                ),

            )
            .values(
                "id",
                "full_name",
                "region_choices",
                "name",
                "ai_violation",
                "operator_violation",
            )
        )

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")
        city_id = self.request.query_params.get("city")

        if region_id:
            return self.get_user_violation_region(user=user, region_id=region_id)
        elif city_id:
            return self.get_user_violation_city(user=user, city_id=city_id)
        return self.get_user_violations(user=user)

    def _execute(self, *args, **kwargs):
        users = self.get_queryset()
        return self.get_paginated_response(
            users, context={"request": self.request}
        )


class OperatorViolationsExcelController(OperatorViolationsController):

    def _execute(self, *args, **kwargs):
        data = self.get_queryset()

        wb = Workbook()
        ws = wb.active
        ws.title = "Operator Violations"

        ws.append([
            "Full Name",
            "Region_Name",
            "City",
            "AI Violations",
            "Operator Violations",
            "Total",
        ])

        for item in data:
            ai = item.get("ai_violation", 0)
            operator = item.get("operator_violation", 0)

            ws.append([
                item.get("full_name", "-"),
                item.get("region_name", "-"),
                item.get("name", "-"),
                ai,
                operator,
                ai + operator,
            ])

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
        )
        response["Content-Disposition"] = (
            'attachment; filename="operator_violations.xlsx"'
        )

        return response






class InspectorFacilityController(BaseController):
    response_serializer_class = InspectorFacilitySerializer

    def base_queryset(self):
        return (
            User.objects.filter(role=User.UserRoles.INSPECTOR).annotate(
                region_choices=F("region__region_choices"),
                city_name=F("city__name"),
                facility_count=Coalesce(
                    Count("facility"),
                    0,
                ),
                conclusion_count=Coalesce(
                    Count("conclution_inspector"),
                    0,
                )
            ).values(
                "id",
                "full_name",
                "region_choices",
                "city_name",
                "facility_count",
                "conclusion_count",
            )
        )

    def get_user_role(self, user):
        qs = self.base_queryset()
        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            return qs
        return qs.filter(region_id=user.region.id)

    def get_user_region(self, user, region_id):
        if user.role not in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ] and str(region_id) != str(user.region_id):
            return []

        return self.base_queryset().filter(region_id=region_id)

    def get_user_city(self, user, city_id):
        if user.role not in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ] and str(city_id) != str(user.city_id):
            return []

        return self.base_queryset().filter(city_id=city_id)

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")
        city_id = self.request.query_params.get("city")

        if region_id:
            return self.get_user_region(user, region_id)
        if city_id:
            return self.get_user_city(user, city_id)
        return self.get_user_role(user)

    def _execute(self, *args, **kwargs):
        result = self.get_queryset()
        return self.get_paginated_response(result, context={"request": self.request})


class InspectorFacilityExelController(InspectorFacilityController):
    def _execute(self, *args, **kwargs):
        user = self.request.user
        queryset = self.get_queryset()

        wb = Workbook()
        ws = wb.active
        ws.title = "Inspectors"

        headers = [
            "ID",
            "Full Name",
            "Region",
            "City",
            "Facility Count",
            "Conclusion Count",
        ]

        ws.append(headers)

        for item in queryset:
            ws.append([
                item.get("id"),
                item.get("full_name"),
                item.get("region_choices"),
                item.get("city_name"),
                item.get("facility_count"),
                item.get("conclusion_count"),
            ])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="inspectors.xlsx"'

        wb.save(response)
        return response


class ConclusionUserController(BaseController):
    response_serializer_class = InspectorFacilitySerializer

    def base_queryset(self):
        return (
            User.objects.filter(role=User.UserRoles.COMPLAINANT).annotate(
                region_choices=F("region__region_choices"),
                city_name=F("city__name"),
                conclusion_count=Coalesce(
                    Count("conclution_compliance"),
                    0,
                )
            ).values(
                "id",
                "full_name",
                "region_choices",
                "city_name",
                "conclusion_count",
            )
        )

    def get_user_role(self, user):
        qs = self.base_queryset()
        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            return qs
        return qs.filter(region_id=user.region.id)

    def get_user_region(self, user, region_id):
        if user.role not in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ] and str(region_id) != str(user.region_id):
            return []

        return self.base_queryset().filter(region_id=region_id)

    def get_user_city(self, user, city_id):
        if user.role not in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ] and str(city_id) != str(user.city_id):
            return []

        return self.base_queryset().filter(city_id=city_id)

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")
        city_id = self.request.query_params.get("city")

        if region_id:
            return self.get_user_region(user, region_id)
        if city_id:
            return self.get_user_city(user, city_id)
        return self.get_user_role(user)

    def _execute(self, *args, **kwargs):
        result = self.get_queryset()
        return self.get_paginated_response(result, context={"request": self.request})


class ConclusionUserExelController(ConclusionUserController):

    def _execute(self, *args, **kwargs):
        user = self.request.user
        queryset = self.get_queryset()

        wb = Workbook()
        ws = wb.active
        ws.title = "Complainants"

        headers = [
            "ID",
            "Full Name",
            "Region",
            "City",
            "Conclusion Count",
        ]

        ws.append(headers)

        for item in queryset:
            ws.append([
                item.get("id"),
                item.get("full_name"),
                item.get("region_choices"),
                item.get("city_name"),
                item.get("conclusion_count"),
            ])

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = (
            'attachment; filename="conclusion_users.xlsx"'
        )

        wb.save(response)
        return response
