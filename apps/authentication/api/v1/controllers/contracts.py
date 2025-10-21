from rest_framework.response import Response
from rest_framework import status
from apps.authentication.api.v1.serializers.contracts_serializers import (
    EmploymentContractSerializer,
    EmploymentContractShortSerializer,
)
from apps.core.controllers import BaseCRUDController
from apps.authentication.models import EmploymentContract


class EmploymentContractController(BaseCRUDController):
    response_serializer_class = EmploymentContractShortSerializer
    serializer_class = EmploymentContractSerializer

    def post(self, *args, **kwargs) -> Response:
        serializer = EmploymentContractSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        employment_contract = serializer.save()
        return self.get_response_object(
            employment_contract,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )

    def get(self, *args, **kwargs) -> Response:
        contracts = EmploymentContract.objects.filter(
            user__region=self.request.user.region
        ).select_related("user", "user__region", "user__city")
        return self.get_paginated_response(contracts, context={"request": self.request})
