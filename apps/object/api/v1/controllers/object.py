from urllib.request import Request

from rest_framework import status
from rest_framework.exceptions import NotFound

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.object.api.v1.filters.object_filter import FacilityFilter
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
)
from apps.object.api.v1.business_logic.object import FacilitySyncCreateUpdateBusinessLogic
from apps.object.models import Facility, Organization, FacilityFile, Region, City
from rest_framework.response import Response
from django.db.models import Count, Sum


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
    def __init__(self, request, facility_id: int):
        super().__init__(request)
        self.facility_id = facility_id

    def patch(self, *args, **kwargs):
        # response_data = FacilitySyncCreateUpdateBusinessLogic.check_object(self.facility_id)
        # if not response_data:
        #     raise NotFound(detail="Object not found in shaffof.")
        #
        # region_data = response_data["city"]["region"]
        # region, _ = Region.objects.get_or_create(
        #     shaffof_region_id=region_data["shaffof_region_id"],
        #     defaults={"name": region_data["name"]}
        # )
        #
        # city_data = response_data["city"]
        # city, _ = City.objects.get_or_create(
        #     shaffof_city_id=city_data["shaffof_city_id"],
        #     defaults={"name": city_data["name"], "region": region}
        # )
        #
        # inspector_data = response_data["inspector"]
        # inspector, _ = User.objects.get_or_create(
        #     username=inspector_data["username"],
        #     defaults={
        #         "full_name": inspector_data["full_name"],
        #         "phone_number": inspector_data["phone_number"],
        #         "role": inspector_data["role"],
        #     },
        # )
        #
        # facility_defaults = {
        #     "city": city,
        #     "inspector": inspector,
        #     "name": response_data["name"],
        #     "square": response_data["square"],
        #     "storeys_number": response_data["storeys_number"],
        #     "facility_ownership": response_data["facility_ownership"],
        #     "facility_type": response_data["facility_type"],
        #     "latitude": response_data["latitude"],
        #     "longitude": response_data["longitude"],
        #     "address": response_data["address"],
        #     "status": response_data["status"],
        # }
        #
        # facility, created = Facility.objects.update_or_create(
        #     id=self.facility_id,
        #     defaults=facility_defaults,
        # )

        # message = "Facility created successfully." if created else "Facility updated successfully."
        return Response({"message": "Response is OK"})


class ApplicationSyncCreateUpdateController(BaseCRUDController):
    def __init__(self, request, application_id: int):
        super().__init__(request)
        self.application_id = application_id

    def patch(self, *args, **kwargs):
        return Response({"message": "Response is OK"})