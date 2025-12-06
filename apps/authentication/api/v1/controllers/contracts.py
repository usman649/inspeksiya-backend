from urllib.request import Request

from rest_framework.response import Response
from rest_framework import status

from apps.authentication.api.v1.filters.contracts_filter import (
    EmploymentContractListFilter,
    UniversalDocumentFilter,
)
from apps.authentication.api.v1.serializers.contracts_serializers import (
    EmploymentContractSerializer,
    EmploymentContractShortSerializer,
    UniversalDocumentSerializer,
    UniversalDocumentShortSerializer,
    EmploymentContractDetailSerializer,
    UniversalDocumentDetailSerializer,
)
from apps.core.controllers import BaseCRUDController
from apps.authentication.models import EmploymentContract, UniversalDocument, User


class EmploymentContractListController(BaseCRUDController):
    response_serializer_class = EmploymentContractShortSerializer
    serializer_class = EmploymentContractSerializer
    filterset_class = EmploymentContractListFilter

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            qs = EmploymentContract.objects.select_related(
                "user", "user__region", "user__city"
            ).order_by("-start_date")
        else:
            qs = (
                EmploymentContract.objects.filter(user__region=user.region)
                .select_related("user", "user__region", "user__city")
                .order_by("-start_date")
            )
        return qs

    def get(self, *args, **kwargs) -> Response:
        contracts_qs = self.filterset_class(
            self.request.query_params,
            queryset=self.get_queryset(),
        ).qs
        return self.get_paginated_response(
            contracts_qs, context={"request": self.request}
        )

    def post(self, *args, **kwargs) -> Response:
        serializer = EmploymentContractSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        employment_contract = serializer.save()
        return self.get_response_object(
            employment_contract,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class EmploymentContractUpdateDetailsController(BaseCRUDController):
    response_serializer_class = EmploymentContractDetailSerializer
    serializer_class = EmploymentContractSerializer

    def __init__(self, request: Request, contract_obj: EmploymentContract):
        super().__init__(request)
        self.contract_obj = contract_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = EmploymentContractSerializer(
            data=self.request.data,
            instance=self.contract_obj,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        contract = serializer.save()
        return self.get_response_object(
            contract, status_code=status.HTTP_200_OK, context={"request": self.request}
        )

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.contract_obj,
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )


class UniversalDocumentCreateListController(BaseCRUDController):
    response_serializer_class = UniversalDocumentShortSerializer
    serializer_class = UniversalDocumentSerializer
    filterset_class = UniversalDocumentFilter

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            qs = UniversalDocument.objects.select_related(
                "user", "user__region", "user__city"
            )
        else:
            qs = UniversalDocument.objects.filter(
                user__region=user.region
            ).select_related("user", "user__region", "user__city")
        return qs

    def post(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        universal_document = serializer.save()
        return self.get_response_object(
            universal_document,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )

    def get(self, *args, **kwargs) -> Response:
        contracts_qs = self.filterset_class(
            self.request.query_params,
            queryset=self.get_queryset(),
        ).qs
        return self.get_paginated_response(
            contracts_qs, context={"request": self.request}
        )


class UniversalDocumentUpdateDetailsController(BaseCRUDController):
    response_serializer_class = UniversalDocumentDetailSerializer
    serializer_class = UniversalDocumentSerializer

    def __init__(self, request: Request, universal_document_obj: UniversalDocument):
        super().__init__(request)
        self.universal_document_obj = universal_document_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.universal_document_obj,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        universal_document = serializer.save()
        return self.get_response_object(
            universal_document,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.universal_document_obj,
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )
