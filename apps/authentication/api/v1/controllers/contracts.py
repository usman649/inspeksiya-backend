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
from apps.core.models import Log
from apps.core.utils import make_payload_values_for_update, save_log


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

        payload = {
            "user_id": employment_contract.user.id,
            "full_name": employment_contract.user.full_name,
            "data": serializer.data
        }
        save_log(user=self.request.user.id, log_type=Log.LogType.CONTRACT, action=Log.Action.ADD, method=Log.Method.POST, payload=payload)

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
        old = self.serializer_class(self.contract_obj).data
        serializer = EmploymentContractSerializer(
            data=self.request.data,
            instance=self.contract_obj,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        contract = serializer.save()

        new = serializer.data
        payload = {
            "id": contract.id,
            "user_id": contract.user.id,
            "full_name": contract.user.full_name,
            "values": make_payload_values_for_update(old, new)
        }
        save_log(user=self.request.user.id, log_type=Log.LogType.CONTRACT, action=Log.Action.UPDATE, method=Log.Method.PATCH, payload=payload)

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

        payload = {
            "user_id": universal_document.user.id,
            "full_name": universal_document.user.full_name,
            "data": serializer.data
        }
        save_log(user=self.request.user.id, log_type=Log.LogType.VACATION, action=Log.Action.ADD, method=Log.Method.POST, payload=payload)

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
        old = self.serializer_class(self.universal_document_obj).data
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.universal_document_obj,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        universal_document = serializer.save()

        new = serializer.data
        payload = {
            "id": universal_document.id,
            "user_id": universal_document.user.id,
            "full_name": universal_document.user.full_name,
            "values": make_payload_values_for_update(old, new)
        }
        save_log(user=self.request.user.id, log_type=Log.LogType.VACATION, action=Log.Action.UPDATE, method=Log.Method.PATCH, payload=payload)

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
