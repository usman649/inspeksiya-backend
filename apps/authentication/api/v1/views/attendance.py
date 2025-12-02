from drf_yasg import openapi

from apps.authentication.api.v1.controllers.attendance import AttendanceController
from apps.core.permissions import IsHrPermission, IsOperatorPermission
from rest_framework.views import APIView
from apps.core.swagger import auto_schema


class AttendanceListView(APIView):
    permission_classes = [IsHrPermission | IsOperatorPermission]

    @auto_schema(
        controller_map={200: AttendanceController},
        tags=["Attendance"],
        operation_description="Inspektor's Attendance list",
        manual_parameters=[
            openapi.Parameter(
                name="user_full_name",
                in_=openapi.IN_QUERY,
                description="Inspector full name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="status",
                in_=openapi.IN_QUERY,
                description="Inspector status (absent, late, on_time)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="from",
                in_=openapi.IN_QUERY,
                description="From date",
                type=openapi.FORMAT_DATE,
            ),
            openapi.Parameter(
                name="to",
                in_=openapi.IN_QUERY,
                description="To date",
                type=openapi.FORMAT_DATE,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return AttendanceController(self.request).execute()
