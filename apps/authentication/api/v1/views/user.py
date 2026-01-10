from drf_yasg import openapi
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authentication.models import User
from apps.core.core import APIViewObject
from apps.authentication.api.v1.controllers.login import (
    UserLoginController,
    UserMeController,
    UserCreateListController,
    UserByIDADetailUpdateDeleteController,
    InspektorStatisticsController,
    InspektorStatisticsController,
    UserMeDetailController,
    UserResultController,
    UserResultExcelController,
    OperatorViolationsController,
    OperatorViolationsExcelController,
    InspectorFacilityController,
    InspectorFacilityExelController,
    ConclusionUserController,
    ConclusionUserExelController
)
from apps.core.exceptions import ObjectNotFoundException
from apps.core.permissions import IsHrPermission, IsOperatorPermission
from apps.core.swagger import auto_schema


class InspektorStatisticsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @auto_schema(
        controller_map={200: InspektorStatisticsController},
        tags=["Statistics"],
        operation_description="Inspektor's quantity",
    )
    def get(self, request, *args, **kwargs):
        return InspektorStatisticsController(request=request).execute()


class UserCreateListAPIView(APIView):
    permission_classes = [IsHrPermission | IsOperatorPermission]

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
                name="search",
                in_=openapi.IN_QUERY,
                description="Filter by full name or username or phone number",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="role",
                in_=openapi.IN_QUERY,
                description="Filter by rol",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Filter region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Filter city",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="is_contracted",
                in_=openapi.IN_QUERY,
                description="Is contracted",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                name="is_active",
                in_=openapi.IN_QUERY,
                description="Filter is_active",
                type=openapi.TYPE_BOOLEAN,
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


class UserByIDDetailUpdateDeleteAPIView(APIViewObject):
    permission_classes = [IsHrPermission | IsOperatorPermission]
    model = User
    lookup_field = "id"

    def get_object(self):
        user = self.request.user
        obj = super().get_object()
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return obj
        if obj.region != user.region:
            raise ObjectNotFoundException(
                message="User not found.", message_key="user_not_found"
            )
        return obj

    @auto_schema(
        controller_map={200: UserByIDADetailUpdateDeleteController},
        tags=["User"],
        operation_description="Login",
    )
    def get(self, request, *args, **kwargs):
        return UserByIDADetailUpdateDeleteController(
            request=request, user_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: UserByIDADetailUpdateDeleteController},
        tags=["User"],
        operation_description="User Update",
    )
    def patch(self, request, *args, **kwargs):
        return UserByIDADetailUpdateDeleteController(
            request=request, user_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: UserByIDADetailUpdateDeleteController},
        tags=["User"],
        operation_description="User delete",
    )
    def delete(self, request, *args, **kwargs):
        return UserByIDADetailUpdateDeleteController(
            request=request, user_obj=self.get_object()
        ).execute()


class UserMeAPIView(APIViewObject):
    permission_classes = [IsAuthenticated]

    @auto_schema({200: UserMeController}, tags=["User"], operation_description="Me")
    def get(self, *args, **kwargs) -> Response:
        return UserMeController(request=self.request).execute()

    @auto_schema(
        controller_map={200: UserMeDetailController},
        tags=["User"],
        operation_description="User Update",
    )
    def patch(self, *args, **kwargs) -> Response:
        return UserMeController(request=self.request).execute()


class UserResultView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: UserResultController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="User information filter by region",
                type=openapi.TYPE_INTEGER,
            ),

        ]
    )
    def get(self, request, *args, **kwargs):
        return UserResultController(request=request).execute()


class UserResultExelView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: UserResultExcelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="User information filter by region",
                type=openapi.TYPE_INTEGER,
            ),

        ]
    )
    def get(self, request, *args, **kwargs):
        return UserResultExcelController(request=request).execute()


class OperatorViolationsView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: OperatorViolationsController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Operator violation count filter by region",
                type=openapi.TYPE_INTEGER,

            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Operator violation count filter by city",
                type=openapi.TYPE_INTEGER,

            )

        ]
    )
    def get(self, request, *args, **kwargs):
        return OperatorViolationsController(request=request).execute()


class OperatorViolationsExelView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: OperatorViolationsExcelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Operator violation count filter by region",
                type=openapi.TYPE_INTEGER,

            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Operator violation count filter by city",
                type=openapi.TYPE_INTEGER,

            )

        ]
    )
    def get(self, request, *args, **kwargs):
        return OperatorViolationsExcelController(request=request).execute()


class InspectorFacilityView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: InspectorFacilityController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Facility filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Facility filter by city",
                type=openapi.TYPE_INTEGER,
            )
        ]

    )
    def get(self, request, *args, **kwargs):
        return InspectorFacilityController(request=request).execute()


class InspectorFacilityExelView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: InspectorFacilityExelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Facility filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Facility filter by city",
                type=openapi.TYPE_INTEGER,
            )
        ]

    )
    def get(self, request, *args, **kwargs):
        return InspectorFacilityExelController(request=request).execute()


class ConclusionUserView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ConclusionUserController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Facility filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Facility filter by city",
                type=openapi.TYPE_INTEGER,
            )
        ]

    )
    def get(self, request, *args, **kwargs):
        return ConclusionUserController(request=request).execute()


class ConclusionUserExelView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ConclusionUserExelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Facility filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Facility filter by city",
                type=openapi.TYPE_INTEGER,
            )
        ]

    )
    def get(self, request, *args, **kwargs):
        return ConclusionUserExelController(request=request).execute()
