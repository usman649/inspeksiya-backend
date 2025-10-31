from urllib.request import Request

from rest_framework import status

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.object.api.v1.filters.object_filter import (
    FacilityFilter,
    ApplicationTypeFilter,
    ConclutionInspectorFilter,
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
)
from apps.object.models import (
    Facility,
    Organization,
    FacilityFile,
    Region,
    Application,
    Conclution,
)
from rest_framework.response import Response
from django.db.models import Count, Sum, F
from apps.core.exceptions import ConclutionEndedAtTimeException
from datetime import datetime


class ConclutionCreateListController(BaseCRUDController):
    response_serializer_class = ConclutionSerializer
    serializer_class = ConclutionCreateSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_HR]:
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
        self.conclution.is_viewed = True
        self.conclution.save()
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
        filterset = FacilityFilter(
            self.request.query_params, queryset=self.get_queryset()
        )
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
        return self.get_response_object(
            status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )


class ApplicationSyncCreateUpdateController(BaseCRUDController):

    def post(self, *args, **kwargs):
        return self.get_response_object(
            status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )


class ApplicationListController(BaseController):
    response_serializer_class = ApplicationListSerializer

    def get_queryset(self):
        return Application.objects.all()

    def _execute(self, *args, **kwargs):
        applications = ApplicationTypeFilter(
            self.request.query_params, queryset=self.get_queryset()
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
        response = self.get_response_object(
            obj=self.application_obj, context={"request": self.request}
        )

        external_data = {
            "task_ids": [226316023, 226321003, 146316003],
            "funding_source": {
                "id": 2,
                "name": "Buyurtmachi",
                "description": "Buyurtmachining o'z mablag'lari hisobidan",
            },
            "monitoring_object": {
                "id": 179238,
                "name": "Yangiariq tumani 23-son maktab  (Hojatxona)",
                "gnk_id": "2501332330101003",
                "project_type_id": 11,
                "end_term_work_days": "45",
            },
            "price_supervision_service": "55245872.03",
            "sphere": {
                "id": 57,
                "name_uz": "Ko'p xonadonli uy-joylar",
            },
            "program": {
                "id": 11,
                "name_uz": "Investitsiya dasturi 2023 PQ-465",
            },
            "administrative_files": [
                {"url": "https://api-test.uz"},
            ],
            "object_type": {"id": 2, "name": "Bino", "description": "Bino Inshoat"},
            "lawyer_status": {"id": 2, "name": "Yangi"},
            "images": [{"url": "https://api-test.uz"}],
            "blocks": [
                {
                    "id": 88252,
                    "name": "A",
                    "mode": {"id": 1, "name": "Bino"},
                    "type": {"id": 3, "name": "Savdo va xizmat ko'rsatish binosi"},
                    "block_number": "32131",
                    "floor": "2",
                    "construction_area": "206",
                    "count_apartments": "59",
                    "height": 34.13,
                    "length": 32.13,
                    "status": True,
                    "accepted": False,
                    "appearance_type": "light",
                    "selected_work_type": True,
                    "end_date": "-",
                    "task_id": "-",
                    "block_unique_id": "1231",
                }
            ],
            "supervisors": [
                {
                    "id": 557404,
                    "role": {"id": 6, "name": "Texnik nazorat"},
                    "organization_name": '"KARJI-PLAST" MChJ',
                    "fish": "GANIYEV FERUZ TOXIRJONOVICH",
                    "phone_number": "998904931002",
                }
            ],
            "rekvizit": {
                "id": 2,
                "name": "Jizzax viloyati Qurilish sohasida nazorat inspeksiyasi",
            },
            "expertise_files": [
                {"url": "https://api-test.uz"},
            ],
            "user_files": [
                {"url": "https://api-test.uz"},
            ],
        }

        response.data.update(external_data)

        return response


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
        conclutions = Conclution.objects.all()
        return conclutions

    def _execute(self, *args, **kwargs):
        user = self.request.user
        queryset = self.get_queryset()
        if user.role == User.UserRoles.REPUBLIC_OPERATOR:
            queryset = queryset.filter(facility__city__region=user.region)

        conclutions = ConclutionInspectorFilter(
            self.request.query_params, queryset=queryset
        ).qs

        response = (
            conclutions.values(inspector_full_name=F("inspector__full_name"))
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        return self.get_paginated_response(response, context={"request": self.request})
