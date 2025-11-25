from apps.authentication.models import UserAdditionalInformation, User
from apps.authentication.api.v1.serializers.user import InspectorsSyncSerializer
from apps.object.models import Region

import requests
import os
from celery import shared_task
from dotenv import load_dotenv

load_dotenv()


@shared_task(bind=True)
def get_inspectors(self, *args, **kwargs):
    response = requests.post(
        url=(
            f"{os.getenv('SHAFFOF_BASE_URL')}"
            f"api/v1/request/gasn-get-inspectors?per_page=1000"
        ),
        auth=(
            os.getenv("SHAFFOF_API_LOGIN"),
            os.getenv("SHAFFOF_API_PASSWORD"),
        ),
    )

    if response.status_code != 200:
        return

    data = response.json().get("data", [])

    for resp in data:
        username = resp.get("login")
        if User.objects.filter(username=username).exists():
            username = f"{username}_{resp.get('id')}"

        full_name = (
            f"{resp.get('name', '')} {resp.get('surname', '')} "
            f"{resp.get('middle_name', '')}"
        ).strip()

        pinfl = (resp.get("pinfl") or "").strip()
        if not pinfl:
            continue

        region = None
        region_data = resp.get("region")
        if region_data:
            region = Region.objects.filter(
                shaffof_region_id=region_data.get("id")
            ).first()

        payload = {
            "username": username,
            "full_name": full_name,
            "phone_number": (resp.get("phone") or "")[:14],
            "pinfl": pinfl[:14],
            "shaffof_id": resp.get("id"),
            "organization_name": resp.get("organization_name") or "",
            "region": region.id if region else None,
        }

        user_additional = UserAdditionalInformation.objects.filter(
            pinfl=payload["pinfl"]
        ).first()

        if user_additional:
            serializer = InspectorsSyncSerializer(
                instance=user_additional, data=payload
            )
        else:
            serializer = InspectorsSyncSerializer(data=payload)

        serializer.is_valid(raise_exception=True)
        serializer.save()

    return "Done"
