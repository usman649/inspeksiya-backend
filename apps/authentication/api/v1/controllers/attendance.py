from rest_framework.response import Response
from rest_framework import status

from apps.authentication.api.v1.filters.attendance_filter import AttendanceFilter
from apps.authentication.api.v1.serializers.attendance_serializer import (
    AttendanceSerializer,
)
from apps.authentication.models import User
from apps.core.controllers import BaseController
from apps.authentication.api.v1.business_logic.attendance_service import (
    AttendanceService,
)


class AttendanceController(BaseController):
    response_serializer_class = AttendanceSerializer
    filterset_class = AttendanceFilter

    def _execute(self, *args, **kwargs) -> Response:
        request = self.request
        request_user: User = request.user

        from_param = request.query_params.get("from")
        to_param = request.query_params.get("to")
        status_param = request.query_params.get("status")
        name_param = request.query_params.get("user_full_name")

        try:
            working_days = AttendanceService.build_working_days(from_param, to_param)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        users_qs = AttendanceService.get_inspectors(request_user, name_param)
        users_qs = users_qs.filter(is_active=True)


        if not working_days:
            data = [
                {"id": u.id, "full_name": u.full_name, "attendances": []}
                for u in users_qs
            ]
            return Response(
                {
                    "data": data,
                    "additional_data": {
                        "on_time_count": 0,
                        "late_count": 0,
                        "absent_count": 0,
                    },
                },
                status=status.HTTP_200_OK,
            )

        att_qs = AttendanceService.get_attendances(users_qs, working_days)
        by_user_date = AttendanceService.map_attendances_by_user_date(att_qs)
        rows, stats = AttendanceService.assemble(
            users_qs, working_days, by_user_date, status_param
        )
        payload = {
            "data": [
                {
                    "id": r.id,
                    "full_name": r.full_name,
                    "attendances": [
                        {k: v for k, v in item.__dict__.items() if v is not None}
                        for item in r.attendances
                    ],
                }
                for r in rows
            ],
            "additional_data": {
                "on_time_count": stats.on_time_count,
                "late_count": stats.late_count,
                "absent_count": stats.absent_count,
            },
        }
        return Response(payload, status=status.HTTP_200_OK)
