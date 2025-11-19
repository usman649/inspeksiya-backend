from apps.authentication.models import User, UserAdditionalInformation
from apps.object.models import Region
import requests
import os
from celery import shared_task
from dotenv import load_dotenv

load_dotenv()


@shared_task(bind=True)
def get_inspectors(self, *args, **kwargs):
    response = requests.post(
        url=f"{os.getenv('SHAFFOF_BASE_URL')}"
        f"api/v1/request/gasn-get-inspectors?per_page=1000",
        auth=(
            f"{os.getenv('SHAFFOF_API_LOGIN')}",
            f"{os.getenv('SHAFFOF_API_PASSWORD')}",
        ),
    )

    if response.status_code != 200:
        return

    data = response.json().get("data", [])

    for resp in data:
        full_name = (
            f"{resp.get('name', '')} "
            f"{resp.get('surname', '')} "
            f"{resp.get('middle_name', '')}"
        ).strip()
        username = resp.get("login")
        shaffof_id = resp.get("id")

        phone_number = (resp.get("phone") or "")[:14]
        pinfl = (resp.get("pinfl") or "")[:14]
        organization_name = resp.get("organization_name") or ""

        region = None
        region_data = resp.get("region")
        if region_data:
            region = Region.objects.filter(
                shaffof_region_id=region_data.get("id")
            ).first()

        user, created = User.objects.update_or_create(
            username=username,
            defaults={
                "full_name": full_name,
                "password": "1234",
                "role": "inspector",
                "phone_number": phone_number,
                "region": region,
            },
        )

        UserAdditionalInformation.objects.update_or_create(
            user=user,
            defaults={
                "shaffof_id": shaffof_id,
                "organization_name": organization_name,
                "pinfl": pinfl,
            },
        )
        return "Done"
