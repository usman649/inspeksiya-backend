import logging
import time
from datetime import datetime

import requests
from celery import shared_task
from django.conf import settings

from apps.authentication.models import UserAdditionalInformation
from apps.object.models import Facility, CommissioningApplication, City, Region
from apps.object.api.v1.serializers import (
    FacilityShaffofUpdateSerializer,
    FacilityShaffofCreateSerializer,
    FacilityBlockSerializer,
    FacilitySupervisorSerializer,
)
from apps.object.api.v1.business_logic.shaffof_integration import (
    ShaffofFacilityApplicationBusinessLogic,
)

logger = logging.getLogger(__name__)


def send_telegram_notification(message):
    try:
        full_message = message
        requests.get(settings.TELEGRAM_API_URL + full_message, timeout=5)
        logger.info(f"Telegram notification sent: {full_message}")
    except Exception as e:
        logger.error(f"Failed to send Telegram notification: {e}")


@shared_task(bind=True, max_retries=1)
def process_facility_sync_task(self, type_value, task_id):
    types_mapping = {
        1: "registration",
        2: "re_registration",
        3: "facility",
        4: "commissioning",
    }

    if type_value == 4:
        commissioning_application = CommissioningApplication.objects.filter(
            task_id=task_id
        )
        status_code, shaffof_data = (
            ShaffofFacilityApplicationBusinessLogic.get_applications_facilities(
                type_=type_value, task_id=task_id, self=self
            )
        )
        if status_code != 200:
            return {
                "success": False,
                "task_id": task_id,
                "reason": "Status code is not 200",
            }
        else:
            _create_commissioning_application(shaffof_data, task_id)
            return

    facility_type = types_mapping.get(type_value)

    logger.info(f"Processing sync - task_id: {task_id}, type: {facility_type}")

    try:
        time.sleep(0.5)
        status_code, shaffof_data = (
            ShaffofFacilityApplicationBusinessLogic.get_applications_facilities(
                type_=type_value, task_id=task_id, self=self
            )
        )

        logger.info(f"Shaffof API response - status: {status_code}, task_id: {task_id}")

        if status_code != 200:
            telegram_msg = (
                f"Shaffof task_id: {task_id}, type: {facility_type}, "
                f"status: {status_code}\n"
                f"ZeroDev status: Skipped - Status code is not 200"
            )
            send_telegram_notification(telegram_msg)
            logger.warning(
                f"Skipped processing - task_id: {task_id}, status_code: {status_code}"
            )
            return {
                "success": False,
                "task_id": task_id,
                "reason": "Status code is not 200",
            }

        facility = Facility.objects.filter(
            shaffof_id=task_id, facility_application_type=facility_type
        ).first()

        if facility:
            result = _update_facility(facility, shaffof_data)
            # telegram_msg = (
            #     f"Shaffof task_id: {task_id}, type: {facility_type}, "
            #     f"status: {status_code}\n"
            #     f"ZeroDev status: Updated successfully"
            # )
            logger.info(f"Facility updated - task_id: {task_id}")
        else:
            result = _create_facility(shaffof_data, facility_type, task_id)
            # telegram_msg = (
            #     f"Shaffof task_id: {task_id}, type: {facility_type}, "
            #     f"status: {status_code}\n"
            #     f"ZeroDev status: Created successfully"
            # )
            logger.info(f"Facility created - task_id: {task_id}")

        # send_telegram_notification(telegram_msg)

        return {"success": True, "task_id": task_id}

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error processing sync - task_id: {task_id}, error: {error_msg}")

        telegram_msg = (
            f"Shaffof task_id: {task_id}\n, type: {facility_type},\n"
            f"status: {status_code if 'status_code' in locals() else 'N/A'}\n"
            f"ZeroDev status: ERROR - {error_msg}"
        )

        # send_telegram_notification(telegram_msg)

        raise self.retry(exc=e, countdown=10 * self.request.retries)


def _update_facility(facility, shaffof_data):
    data = shaffof_data.get("data", {})

    if data.get("region"):
        data["region"] = data["region"].get("id")

    if data.get("inspector"):
        data["inspector"] = data["inspector"].get("id")

    blocks = data.pop("blocks", None)
    supervisors = data.pop("users", [])
    shaffof_status = data.pop("status", {})

    if (
        facility.facility_application_type == "facility"
        and data.get("inspector") is None
    ):
        data["inspector"] = _find_inspektor_shaffof_id(supervisors)

    if not UserAdditionalInformation.objects.filter(
        shaffof_id=data.get("inspector")
    ).exists():
        data["inspector"] = None

    # supervisors, blocks,

    if blocks:
        for block in blocks:
            block["facility"] = facility.id
            serializer_block = FacilityBlockSerializer(data=block)
            serializer_block.is_valid(raise_exception=True)

            if facility.blocks.filter(
                shaffof_block_id=serializer_block.validated_data.get("shaffof_block_id")
            ).exists():
                continue

            serializer_block.save()

    if supervisors:
        # facility.supervisors
        for supervisor in supervisors:
            supervisor["facility"] = facility.id
            serializer_supervisor = FacilitySupervisorSerializer(data=supervisor)
            serializer_supervisor.is_valid(raise_exception=True)

            if facility.supervisors.filter(
                shaffof_id=serializer_supervisor.validated_data.get("shaffof_id")
            ).exists():
                continue

            serializer_supervisor.save()

    if facility.facility_application_type in [
        "registration",
        "re_registration",
        "commissioning",
    ]:
        data["application_status"] = _convert_application_status(shaffof_status)
    else:

        data["status"] = _convert_facility_status(shaffof_status)

    update_serializer = FacilityShaffofUpdateSerializer(
        facility, data=data, partial=True
    )
    update_serializer.is_valid(raise_exception=True)
    update_serializer.save()

    logger.info(f"Facility updated - ID: {facility.id}")
    return {"updated": True, "facility_id": facility.id}


def _create_facility(shaffof_data, facility_type, task_id):
    data = shaffof_data.get("data", {})

    blocks = data.pop("blocks", None)
    supervisors = data.pop("users", [])
    shaffof_status = data.pop("status", {})

    if data.get("region"):
        data["region"] = data["region"].get("id")

    if data.get("inspector"):
        data["inspector"] = data["inspector"].get("id")

    data["facility_application_type"] = facility_type

    data["shaffof_id"] = task_id

    if facility_type == "facility" and data.get("inspector") is None:
        data["inspector"] = _find_inspektor_shaffof_id(supervisors)

    if not UserAdditionalInformation.objects.filter(
        shaffof_id=data.get("inspector")
    ).exists():
        data["inspector"] = None

    if facility_type in ["registration", "re_registration", "commissioning"]:
        data["application_status"] = _convert_application_status(shaffof_status)
    else:
        data["status"] = _convert_facility_status(shaffof_status)

    create_serializer = FacilityShaffofCreateSerializer(data=data)

    create_serializer.is_valid(raise_exception=True)
    create_serializer.save()

    facility_id = create_serializer.data.get("id")
    logger.info(f"Facility created - ID: {facility_id}, task_id: {task_id}")
    if blocks:
        for block in blocks:
            block["facility"] = facility_id
            serializer_block = FacilityBlockSerializer(data=block)
            serializer_block.is_valid(raise_exception=True)
            serializer_block.save()

    logger.info(f"No Created blocks for facility {facility_id}")
    if supervisors:
        for supervisor in supervisors:
            supervisor["facility"] = facility_id
            serializer_supervisor = FacilitySupervisorSerializer(data=supervisor)
            serializer_supervisor.is_valid(raise_exception=True)
            serializer_supervisor.save()

        logger.info(
            f"Created {len(supervisors)} supervisors for facility {facility_id}"
        )
    logger.info(f"No Created supervisors for facility {facility_id}")

    return {"created": True, "facility_id": facility_id}


def _convert_application_status(shaffof_status):
    status_mapping = {
        1: "new",
        2: "inspector",
        3: "register",
        4: "accepted",
        5: "rejected",
        6: "cancelled",
        7: "inspector_director",
    }
    application_status = status_mapping.get(shaffof_status)

    return application_status


def _convert_facility_status(shaffof_status):
    status_mapping = {
        2: "in_process",
        3: "freezed",
        4: "stopped",
        5: "finished",
        6: "cancelled",
    }
    facility_status = status_mapping.get(shaffof_status.get("id"))

    return facility_status


def _find_inspektor_shaffof_id(supervisor_list):
    for supervisor in supervisor_list:
        if supervisor["role"]["id"] == 3 or supervisor["role"]["name"] == "Inspektor":
            return supervisor["id"]


def _create_commissioning_application(shaffof_data, task_id):
    statuses = {
        1: "new",
        2: "assign_object",
        3: "sent_to_organizations",
        4: "at_inspector",
        5: "at_operator",
        6: "boss_reviewing",
        7: "permit_issued",
        8: "sent_to_department",
        9: "inspection_rejected",
        10: "organization_rejected",
        11: "canceled",
    }

    data = shaffof_data.get("data", {})

    region_data = data.get("region", {})
    district_data = data.get("district", {})

    region = None
    if region_data and region_data.get("id"):
        try:
            region = Region.objects.get(shaffof_region_id=region_data.get("id"))
        except Region.DoesNotExist:
            logger.info(
                f"Region with shaffof_region_id {region_data.get('id')} not found"
            )

    city = None
    if district_data and district_data.get("id"):
        try:
            city = City.objects.get(shaffof_city_id=district_data.get("id"))
        except City.DoesNotExist:
            logger.info(
                f"City with shaffof_city_id {district_data.get('id')} not found"
            )

    expire_date = None
    if data.get("expiry_date"):
        try:
            expire_date = datetime.fromisoformat(
                data["expiry_date"].replace("Z", "+00:00")
            )
        except (ValueError, AttributeError):
            logger.info(f"Could not parse expiry_date: {data.get('expiry_date')}")

    end_date = None
    if data.get("end_date"):
        try:
            end_date = datetime.fromisoformat(data["end_date"].replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            logger.info(f"Could not parse end_date: {data.get('end_date')}")

    application_data = {
        "task_id": task_id,
        "shaffof_id": int(data.get("id")),
        "api_type": CommissioningApplication.CommissioningApplicationApiType.MYGOV,
        "region": region,
        "city": city,
        "status": statuses.get(data.get("status")),
        "object_id": data.get("object_id") or 0,
        "customer": data.get("customer") or "",
        "customer_inn": data.get("customer_inn") or "",
        "property_owner": data.get("property_owner") or "",
        "propertry_tin": data.get("property_tin") or "",
        "expire_date": expire_date,
        "expired": data.get("expired") or 0,
        "current_node": data.get("current_node") or "",
        "building_cadastral": data.get("building_cadastral") or "",
        "building_address": data.get("building_address") or "",
        "building_name": data.get("building_name") or "",
        "building_type_name": data.get("building_type_name") or "",
        "user_type": data.get("user_type") or "",
        "cadastral_passport_object_file": data.get("cadastral_passport_object_file")
        or "",
        "cadastral_passport_object": data.get("cadastral_passport_object") or "",
        "ownership_document": data.get("ownership_document") or "",
        "act_acceptance_customer_file": data.get("act_acceptance_customer_file") or "",
        "declaration_conformity_file": data.get("declaration_conformity_file") or "",
        "conclusion_approved_planning_file": data.get(
            "conclusion_approved_planning_file"
        )
        or "",
        "number_conclusion_project": data.get("number_conclusion_project") or "",
        "end_date": end_date,
        "expiry_day": data.get("expiry_day") or 0,
        "object": data.get("object") or "",
        "monitoring": data.get("monitoring") or "",
    }

    application, created = CommissioningApplication.objects.update_or_create(
        shaffof_id=int(data.get("id")), defaults=application_data
    )

    return application
