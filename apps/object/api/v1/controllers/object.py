from urllib.request import Request

from rest_framework import status

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.object.api.v1.filters.object_filter import (
    FacilityFilter,
    ApplicationTypeFilter,
    ConclutionInspectorFilter,
    ApplicationRegionFilter,
)
from apps.object.api.v1.serializers.object import (
    FacilityShortSerializer,
    FacilityDetailSerializer,
    FacilityCreateUpdateSerializer,
    OrganizationSerializer,
    OrganizationCreateUpdateSerializer,
    FacilityFileSerializer,
    FacilityFileSerializerCreateUpdateSerializer,
    FacilityStatusSerializer,
    FacilityStatusCreateUpdateSerializer,
    ObjectStatisticsSerializer,
    ApplicationListSerializer,
    ApplicationDetailSerializer,
    ConclutionSerializer,
    ConclutionCreateSerializer,
    ConclutionDetailSerializer,
    ConclutionUpdateSerializer,
    ConclutionShaffofFinishedSerializer,
    ConclutionInspectorCountSerializer,
    ApplicationNewStatusCountListSerializer,
    ApplicationRegionCountListSerializer,
    ReportApplicationViolationExeclSerializer,
    ConclutionInspectorExcelSerializer,
)
from apps.object.models import (
    Facility,
    Organization,
    FacilityFile,
    Region,
    Application,
    Conclution,
)
from apps.violation.models import Violation
from rest_framework.response import Response
from django.db.models import Count, Sum, F
from apps.core.exceptions import ConclutionEndedAtTimeException
from datetime import datetime
import csv
from io import StringIO
from django.http import HttpResponse
from django.conf import settings
import requests


class ConclutionCreateListController(BaseCRUDController):
    response_serializer_class = ConclutionSerializer
    serializer_class = ConclutionCreateSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            qs = Conclution.objects.select_related(
                "facility__city__region", "facility__city"
            )
        else:
            qs = Conclution.objects.filter(
                facility__city__region=user.region
            ).select_related("facility__city", "facility__city__region")
        return qs

    def get(self, *args, **kwargs):
        return self.get_paginated_response(
            queryset=self.get_queryset(), context={"request": self.request}
        )

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class ConclutionShaffofFinishedController(BaseController):
    response_serializer_class = ConclutionSerializer
    serializer_class = ConclutionShaffofFinishedSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        conclution = Conclution.objects.filter(
            inspector_id=serializer.validated_data.get("inspector").id
        ).first()
        if conclution.ended_at:
            raise ConclutionEndedAtTimeException()

        conclution.ended_at = datetime.now()
        conclution.save(update_fields=["ended_at"])
        return self.get_response_object(context={"request": self.request})


class ConclutionDetailUpdateController(BaseCRUDController):
    response_serializer_class = ConclutionDetailSerializer
    serializer_class = ConclutionUpdateSerializer

    def __init__(self, request: Request, conclution: Conclution):
        super().__init__(request)
        self.conclution = conclution

    def get(self, *args, **kwargs):
        return self.get_response_object(
            self.conclution, context={"request": self.request}
        )

    def patch(self, *args, **kwargs):
        serializer = self.serializer_class(
            instance=self.conclution,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            self.conclution, context={"request": self.request}
        )


class ObjectsQuantityController(BaseController):
    response_serializer_class = ObjectStatisticsSerializer

    def _execute(self, *args, **kwargs):
        total_objects = Region.objects.annotate(
            facility_quantity=Count("cities__facilities", distinct=True)
        ).values("name", "facility_quantity")
        regions_data = list(total_objects)
        total_facilities = total_objects.aggregate(total=Sum("facility_quantity"))
        return self.get_response_object(
            obj={
                "facility_quantity": total_facilities.get("total", 0),
                "regions_facility_quantity": regions_data,
            },
            context={"request": self.request},
        )


class FacilityListController(BaseCRUDController):
    response_serializer_class = FacilityShortSerializer
    serializer_class = FacilityCreateUpdateSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_COMPLAINANT,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            facility_objects = (
                Facility.objects.all()
                .select_related("inspector", "city", "inspector__inspector_body_cam")
                .prefetch_related(
                    "files", "facility_status", "responsible_organizations"
                )
            )
        else:
            facility_objects = (
                Facility.objects.filter(city__region=user.region)
                .select_related("inspector", "city", "inspector__inspector_body_cam")
                .prefetch_related(
                    "files", "facility_status", "responsible_organizations"
                )
            )
        return facility_objects

    def get(self, *args, **kwargs):
        queryset = self.get_queryset()
        params = self.request.query_params
        object_type = params.get("object_type")

        if object_type and object_type.lower() != "all":
            queryset = queryset.filter(object_type__icontains=object_type)

        filterset = FacilityFilter(params, queryset=queryset)
        facility_objects = filterset.qs

        return self.get_paginated_response(
            facility_objects,
            context={"request": self.request},
        )

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        facility = serializer.save()
        return self.get_response_object(
            facility,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class FacilityCRUDController(BaseCRUDController):
    response_serializer_class = FacilityDetailSerializer
    serializer_class = FacilityCreateUpdateSerializer

    def __init__(self, request: Request, facility: Facility):
        super().__init__(request)
        self.facility = facility

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.facility, context={"request": self.request}
        )

    def patch(self, *args, **kwargs) -> Response:
        serializer = FacilityCreateUpdateSerializer(
            instance=self.facility,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            self.facility, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        self.facility.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )


class OrganizationCreateController(BaseController):
    response_serializer_class = OrganizationSerializer
    serializer_class = OrganizationCreateUpdateSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        organization = serializer.save(facility=self.facility_obj)
        return self.get_response_object(
            organization,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class OrganizationUpdateDeleteController(BaseCRUDController):
    response_serializer_class = OrganizationSerializer
    serializer_class = OrganizationCreateUpdateSerializer

    def __init__(self, request: Request, organization_obj: Organization):
        super().__init__(request)
        self.organization_obj = organization_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.organization_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        organization = serializer.save()
        return self.get_response_object(
            organization,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def delete(self, *args, **kwargs) -> Response:
        self.organization_obj.delete()
        return self.get_response_object(status_code=status.HTTP_204_NO_CONTENT)


class FacilityFileCreateController(BaseController):
    response_serializer_class = FacilityFileSerializer
    serializer_class = FacilityFileSerializerCreateUpdateSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        facility_file = serializer.save(facility=self.facility_obj)
        return self.get_response_object(
            facility_file,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class FacilityFileUpdateDeleteController(BaseCRUDController):
    response_serializer_class = FacilityFileSerializer
    serializer_class = FacilityFileSerializerCreateUpdateSerializer

    def __init__(self, request: Request, facility_file_obj: FacilityFile):
        super().__init__(request)
        self.facility_file_obj = facility_file_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.facility_file_obj,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        facility_file = serializer.save()
        return self.get_response_object(
            facility_file,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def delete(self, *args, **kwargs) -> Response:
        self.facility_file_obj.delete()
        return self.get_response_object(status_code=status.HTTP_204_NO_CONTENT)


class FacilityStatusCreateController(BaseController):
    response_serializer_class = FacilityStatusSerializer
    serializer_class = FacilityStatusCreateUpdateSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        facility_status = serializer.save(facility=self.facility_obj)
        return self.get_response_object(
            facility_status,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class FacilityStatusUpdateDeleteController(BaseCRUDController):
    response_serializer_class = FacilityStatusSerializer
    serializer_class = FacilityStatusCreateUpdateSerializer

    def __init__(self, request: Request, facility_status_obj: Facility):
        super().__init__(request)
        self.facility_status_obj = facility_status_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.facility_status_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        facility_status = serializer.save()
        return self.get_response_object(
            facility_status,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def delete(self, *args, **kwargs) -> Response:
        self.facility_status_obj.delete()
        return self.get_response_object(status_code=status.HTTP_204_NO_CONTENT)


class FacilitySyncCreateUpdateController(BaseCRUDController):

    def post(self, *args, **kwargs):
        message = "Shaffof send new facility sync request"
        try:
            requests.get(settings.TELEGRAM_API_URL + message)
        except Exception as e:
            f"Failed while sending request to telegram client: {e}"
        return self.get_response_object(
            status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )


class ApplicationSyncCreateUpdateController(BaseCRUDController):

    def post(self, *args, **kwargs):
        message = "Shaffof send new application sync request"
        try:
            requests.get(settings.TELEGRAM_API_URL + message)
        except Exception as e:
            f"Failed while sending request to telegram client: {e}"
        return self.get_response_object(
            status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )


class ApplicationListController(BaseController):
    response_serializer_class = ApplicationListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.REPUBLIC_COMPLAINANT,
        ]:
            return Application.objects.all().select_related("district")
        else:
            return Application.objects.filter(
                district__region=user.region
            ).select_related("district")

    def get_queryset_archive(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.REPUBLIC_COMPLAINANT,
        ]:
            return Application.objects.exclude(status="new").select_related("district")
        else:
            return (
                Application.objects.filter(district__region=user.region)
                .exclude(status="new")
                .select_related("district")
            )

    def _execute(self, *args, **kwargs):
        params = self.request.query_params
        if params.get("is_archive") and params.get("is_archive") in [
            "1",
            "true",
            "True",
        ]:
            applications = ApplicationTypeFilter(
                params, queryset=self.get_queryset_archive()
            ).qs
        else:
            applications = ApplicationTypeFilter(
                params, queryset=self.get_queryset()
            ).qs

        return self.get_paginated_response(
            applications, context={"request": self.request}
        )


class ApplicationDetailController(BaseController):
    response_serializer_class = ApplicationDetailSerializer

    def __init__(self, request: Request, application_obj: Application):
        super().__init__(request)
        self.application_obj = application_obj

    def _execute(self, *args, **kwargs):
        return self.get_response_object(
            obj=self.application_obj, context={"request": self.request}
        )


class ApplicationNewStatusCountListController(BaseController):
    response_serializer_class = ApplicationNewStatusCountListSerializer

    def _execute(self, *args, **kwargs):
        application_type_counts = (
            Application.objects.filter(status=Application.ApplicationStatus.NEW)
            .values("application_type")
            .annotate(total=Count("id"))
        )

        response = {
            "registration": 0,
            "re_registration": 0,
            "commissioning": 0,
        }
        for application_type_count in application_type_counts:
            response[application_type_count["application_type"]] = (
                application_type_count["total"]
            )

        return self.get_response_object(response, context={"request": self.request})


class ConclutionInspectorCountListController(BaseController):
    response_serializer_class = ConclutionInspectorCountSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Conclution.objects.select_related(
                "inspector",
                "compliance",
                "facility",
                "facility__city",
                "facility__city__region",
            )
        return Conclution.objects.filter(
            facility__city__region=user.region
        ).select_related(
            "inspector",
            "compliance",
            "facility",
            "facility__city",
            "facility__city__region",
        )

    def _execute(self, *args, **kwargs):
        conclutions = ConclutionInspectorFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs

        response = conclutions.values(
            inspector_pk=F("inspector__id"),
            full_name=F("inspector__full_name"),
            phone_number=F("inspector__phone_number"),
            region=F("inspector__city__region__name"),
        ).annotate(count=Count("id"))

        return self.get_paginated_response(response, context={"request": self.request})


class ApplicationRegionCountListController(BaseController):
    response_serializer_class = ApplicationRegionCountListSerializer

    def get_queryset(self):
        applications = Application.objects.select_related(
            "inspector", "district", "district__region"
        ).filter(application_type__in=[Application.ApplicationType.REGISTRATION, Application.ApplicationType.COMMISSIONING])
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return applications
        return applications.filter(district__region=user.region)

    def get_queryset_regions(self):
        user = self.request.user
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            all_regions = Region.objects.filter(name=user.region)
        else:
            all_regions = Region.objects.all()
        return all_regions

    def _execute(self, *args, **kwargs):
        applications = ApplicationRegionFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        region_counts = applications.values(
            region_name=F("district__region__name")
        ).annotate(count=Count("id"))
        region_count_dict = {r["region_name"]: r["count"] for r in region_counts}
        response = [
            {"region": region.name, "count": region_count_dict.get(region.name, 0)}
            for region in self.get_queryset_regions()
        ]
        return self.get_response(response, many=True, context={"request": self.request})


class ReportApplicationViolationExeclController(BaseController):
    response_serializer_class = ReportApplicationViolationExeclSerializer

    def get_queryset_applications(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Application.objects.select_related("district", "district__region")
        return Application.objects.filter(district__region=user.region).select_related(
            "district", "district__region"
        )

    def get_queryset_violations(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Violation.objects.select_related(
                "facility",
                "facility__city",
                "facility__city__region",
            )
        return Violation.objects.filter(
            facility__city__region=user.region
        ).select_related(
            "facility",
            "facility__city",
            "facility__city__region",
        )

    def _execute(self, *args, **kwargs):
        applications = self.get_queryset_applications()
        violations = self.get_queryset_violations()

        app_reg = (
            applications.filter(
                application_type=Application.ApplicationType.REGISTRATION
            )
            .values(region=F("district__region__name"))
            .annotate(total_registration=Count("id"))
        )
        app_comm = (
            applications.filter(
                application_type=Application.ApplicationType.COMMISSIONING
            )
            .values(region=F("district__region__name"))
            .annotate(total_commissioning=Count("id"))
        )
        viol = violations.values(region=F("facility__city__region__name")).annotate(
            total_violations=Count("id")
        )

        data = {}
        for row in app_reg:
            data[row["region"]] = {
                "total_application_registration": row["total_registration"],
                "total_application_commissioning": 0,
                "total_violations": 0,
            }

        for row in app_comm:
            region = row["region"]
            if region not in data:
                data[region] = {
                    "total_application_registration": 0,
                    "total_application_commissioning": 0,
                    "total_violations": 0,
                }
            data[region]["total_application_commissioning"] = row["total_commissioning"]

        for row in viol:
            region = row["region"]
            if region not in data:
                data[region] = {
                    "total_application_registration": 0,
                    "total_application_commissioning": 0,
                    "total_violations": 0,
                }
            data[region]["total_violations"] = row["total_violations"]

        output = StringIO()
        writer = csv.writer(output, delimiter="\t")

        writer.writerow(
            [
                "Regions",
                "Application Registration",
                "Application Commissioning",
                "Violations",
            ]
        )

        for region, counts in data.items():
            writer.writerow(
                [
                    region,
                    counts["total_application_registration"],
                    counts["total_application_commissioning"],
                    counts["total_violations"],
                ]
            )

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.ms-excel",
        )
        response["Content-Disposition"] = 'attachment; filename="region_report.xls"'

        return response


class ConclutionInspectorCountExcelController(BaseController):
    response_serializer_class = ConclutionInspectorExcelSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Conclution.objects.select_related(
                "inspector",
                "compliance",
                "facility",
                "facility__city",
                "facility__city__region",
            )
        return Conclution.objects.filter(
            facility__city__region=user.region
        ).select_related(
            "inspector",
            "compliance",
            "facility",
            "facility__city",
            "facility__city__region",
        )

    def _execute(self, *args, **kwargs):
        conclutions = self.get_queryset()
        data = conclutions.values(
            inspector_full_name=F("inspector__full_name")
        ).annotate(total=Count("id"))

        output = StringIO()
        writer = csv.writer(output, delimiter="\t")

        writer.writerow(
            [
                "Inspectors",
                "Conclutions",
            ]
        )

        for row in data:
            writer.writerow(
                [
                    (
                        row["inspector_full_name"]
                        if row["inspector_full_name"]
                        else "Unknown"
                    ),
                    row["total"],
                ]
            )

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.ms-excel",
        )
        response["Content-Disposition"] = (
            'attachment; filename="inspector_conclution_report.xls"'
        )

        return response
