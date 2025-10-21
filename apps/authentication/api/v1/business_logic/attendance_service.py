from __future__ import annotations

from dataclasses import dataclass
from datetime import date as dt_date, timedelta, time as dt_time
from typing import Dict, Iterable, List, Optional, Tuple

from django.db.models import QuerySet
from django.utils import timezone

from apps.authentication.models import Attendance, User


NINE_AM_INCLUSIVE = dt_time(9, 0, 59)


@dataclass(frozen=True)
class AttendanceItem:
    date: str
    status: str
    created_at: Optional[str] = None  # ISO string


@dataclass(frozen=True)
class UserAttendanceRow:
    id: int
    full_name: str
    attendances: List[AttendanceItem]


@dataclass(frozen=True)
class AttendanceStats:
    on_time_count: int
    late_count: int
    absent_count: int


class AttendanceService:
    @staticmethod
    def build_working_days(
        from_param: Optional[str], to_param: Optional[str]
    ) -> List[dt_date]:
        if not from_param and not to_param:
            today = timezone.now()
            return [] if today.weekday() == 6 else [today]
        if not (from_param and to_param):
            raise ValueError("Both 'from' and 'to' must be provided together.")
        start = dt_date.fromisoformat(from_param)
        end = dt_date.fromisoformat(to_param)
        if end < start:
            start, end = end, start
        days: List[dt_date] = []
        cur = start
        while cur <= end:
            if cur.weekday() != 6:
                days.append(cur)
            cur += timedelta(days=1)
        return days

    @staticmethod
    def get_inspectors(
        request_user: User, name_filter: Optional[str]
    ) -> QuerySet[User]:
        base = User.objects.filter(role=User.UserRoles.INSPECTOR)
        if request_user.get_role() != User.UserRoles.SUPERADMIN:
            base = base.filter(city=request_user.city, region=request_user.region)
        if name_filter:
            base = base.filter(full_name__icontains=name_filter)
        return base.only("id", "full_name")

    @staticmethod
    def get_attendances(
        users: QuerySet[User], working_days: List[dt_date]
    ) -> QuerySet[Attendance]:
        if not working_days:
            return Attendance.objects.none()
        return (
            Attendance.objects.filter(user__in=users, date__in=working_days)
            .select_related("user")
            .only("id", "date", "created_at", "user__id")
        )

    @staticmethod
    def map_attendances_by_user_date(
        att_qs: Iterable[Attendance],
    ) -> Dict[int, Dict[dt_date, Attendance]]:
        by_user: Dict[int, Dict[dt_date, Attendance]] = {}
        for att in att_qs:
            by_user.setdefault(att.user_id, {})[att.date] = att
        return by_user

    @staticmethod
    def status_from_created_at(created_at) -> str:
        if not created_at:
            return "absent"
        local_dt = timezone.localtime(created_at)
        return "on_time" if local_dt.time() <= NINE_AM_INCLUSIVE else "late"

    @classmethod
    def assemble(
        cls,
        users: Iterable[User],
        working_days: List[dt_date],
        by_user_date: Dict[int, Dict[dt_date, Attendance]],
        status_filter: Optional[str],
    ) -> Tuple[List[UserAttendanceRow], AttendanceStats]:
        on_time = late = absent = 0
        rows: List[UserAttendanceRow] = []

        filter_enabled = status_filter in {"on_time", "late", "absent"}

        for u in users:
            items: List[AttendanceItem] = []
            user_map = by_user_date.get(u.id, {})

            for d in working_days:
                att = user_map.get(d)
                if att:
                    st = cls.status_from_created_at(att.created_at)
                    item = AttendanceItem(
                        date=d.isoformat(),
                        status=st,
                        created_at=timezone.localtime(att.created_at).isoformat(),
                    )
                else:
                    st = "absent"
                    item = AttendanceItem(date=d.isoformat(), status=st)

                if not filter_enabled or st == status_filter:
                    items.append(item)

                if st == "on_time":
                    on_time += 1
                elif st == "late":
                    late += 1
                else:
                    absent += 1

            rows.append(
                UserAttendanceRow(id=u.id, full_name=u.full_name, attendances=items)
            )

        return rows, AttendanceStats(on_time, late, absent)
