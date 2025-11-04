from rest_framework import status
from apps.core.controllers import BaseCRUDController, BaseController
from apps.violation.api.v1.serializers.violation import (
    ViolationCreateSerializer,
    ViolationListSerializer,
    ViolationStatisticsSerializer,
    ViolationSerializer,
    ViolationUpdateSerializer,
    ViolationRegionCountListSerializer,
)
from apps.violation.models import Violation
from django.utils import timezone
from django.db.models import Count, F
from datetime import timedelta
from urllib.request import Request
from apps.violation.api.v1.filters.violation_filter import (
    ViolationFilter,
    ViolationRegionFilter,
)
from apps.authentication.models import User


class ViolationStatisticsController(BaseController):
    response_serializer_class = ViolationStatisticsSerializer

    def _execute(self, *args, **kwargs):
        violations_quantity = Violation.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=30)
        ).count()
        return self.get_response_object(
            obj={"violations_quantity": violations_quantity},
            context={"request": self.request},
        )


class ViolationCreateListController(BaseCRUDController):
    response_serializer_class = ViolationListSerializer
    serializer_class = ViolationCreateSerializer

    def get_queryset(self):
        user = self.request.user
        is_archived = self.request.query_params.get("is_archived")

        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            queryset = Violation.objects.select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )
        else:
            queryset = Violation.objects.filter(
                facility__city__region=user.region
            ).select_related(
                "facility",
                "inspector",
                "facility__city",
                "facility__city__region",
            )

        if is_archived in ["True", "true", "1"]:
            return queryset.filter(
                violation_type__in=[
                    Violation.ViolationType.VIOLATION,
                    Violation.ViolationType.CANCELED,
                    Violation.ViolationType.TECH_PROBLEM,
                ]
            )
        return queryset.filter(violation_type=Violation.ViolationType.NEW)

    def get(self, *args, **kwargs):
        filterset = ViolationFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(filterset, context={"request": self.request})

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        violation = serializer.save()
        return self.get_response_object(
            violation,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class ViolationUpdateDetailController(BaseCRUDController):
    response_serializer_class = ViolationSerializer
    serializer_class = ViolationUpdateSerializer

    def __init__(self, request: Request, violation: Violation):
        super().__init__(request)
        self.violation = violation

    def patch(self, *args, **kwargs):
        data = self.request.data
        serializer = self.serializer_class(
            data=data,
            instance=self.violation,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            self.violation, context={"request": self.request}
        )

    def get(self, *args, **kwargs):
        return self.get_response_object(
            self.violation, context={"request": self.request}
        )


class ViolationRegionCountListController(BaseController):
    response_serializer_class = ViolationRegionCountListSerializer

    def get_queryset(self):
        violations = Violation.objects.select_related(
            "facility",
            "inspector",
            "facility__city",
            "facility__city__region",
        )
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return violations
        return violations.filter(facility__city__region=user.region)

    def _execute(self, *args, **kwargs):

        violations = ViolationRegionFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        response = violations.values(region=F("facility__city__region__name")).annotate(
            total=Count("id")
        )
        return self.get_paginated_response(response, context={"request": self.request})
