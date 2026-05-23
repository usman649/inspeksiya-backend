import logging
import time

import requests
from celery import shared_task
from django.conf import settings

from apps.authentication.models import UserAdditionalInformation
from apps.object.models import Facility, CommissioningApplication, Customer
from apps.object.api.v1.serializers import (
    FacilityShaffofUpdateSerializer,
    FacilityShaffofCreateSerializer,
    FacilityBlockSerializer,
    FacilitySupervisorSerializer,
    CommissioningApplicationSyncSerializer,
    CommissioningApplicationBlockSerializer,
)
from apps.object.api.v1.business_logic.shaffof_integration import (
    ShaffofFacilityApplicationBusinessLogic,
)
from apps.core.utils import save_log, make_payload_values_for_update
from apps.core.models import Log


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
    }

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


@shared_task(bind=True, max_retries=1)
def process_commissioning_sync_task(self, type_value, task_id):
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
    _create_commissioning_application(shaffof_data, task_id)
    return


def _update_facility(facility, shaffof_data):
    data = shaffof_data.get("data", {})

    old = FacilityShaffofUpdateSerializer(facility).data

    if data.get("region"):
        data["region"] = data["region"].get("id")

    if data.get("district"):
        data["city"] = data["district"].get("id")

    if data.get("inspector"):
        data["inspector"] = data["inspector"].get("id")

    blocks = data.pop("blocks", None)
    supervisors = data.pop("users", [])
    shaffof_status = data.pop("status", {})

    customer = None
    for supervisor in supervisors:
        if supervisor["role"]["id"] == 8:

            data_customer = {
                "organization_name": supervisor["organization_name"],
                "identification_number": supervisor["identification_number"],
                "phone_number": supervisor["phone_number"],
            }

            customer = Customer.objects.filter(
                identification_number=data_customer["identification_number"]
            ).first()

            if customer is None:
                customer = Customer.objects.create(**data_customer)
            else:
                customer.organization_name = data_customer["organization_name"]
                customer.phone_number = data_customer["phone_number"]
                customer.save()

            supervisors.remove(supervisor)
            break

    if customer:
        data["customer"] = customer.id

    if (
        facility.facility_application_type == "facility"
        and data.get("inspector") is None
    ):
        data["inspector"] = _find_inspektor_shaffof_id(supervisors)

    supervisors = [s for s in supervisors if s["role"]["id"] != 3]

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

    new = update_serializer.data

    LOG_TYPE_BY_FACILITY_TYPE = {
        "facility": Log.LogType.FACILITY,
        "registration": Log.LogType.REGISTRATION,
        "re_registration": Log.LogType.RE_REGISTRATION,
    }

    save_log(
        log_type=LOG_TYPE_BY_FACILITY_TYPE.get(
            facility.facility_application_type,
            Log.LogType.FACILITY,
        ),
        method=Log.Method.PATCH,
        action=Log.Action.INTEGRATION,
        integration_name="Shaffof",
        payload={
            "id": facility.id,
            "values": make_payload_values_for_update(old=old, new=new),
        },
    )

    logger.info(f"Facility updated - ID: {facility.id}")
    return {"updated": True, "facility_id": facility.id}


def _create_facility(shaffof_data, facility_type, task_id):
    data = shaffof_data.get("data", {})

    blocks = data.pop("blocks", None)
    supervisors = data.pop("users", [])
    shaffof_status = data.pop("status", {})

    if data.get("region"):
        data["region"] = data["region"].get("id")

    if data.get("district"):
        data["city"] = data["district"].get("id")

    if data.get("inspector"):
        data["inspector"] = data["inspector"].get("id")

    data["facility_application_type"] = facility_type

    data["shaffof_id"] = task_id

    customer = None
    for supervisor in supervisors:
        if supervisor["role"]["id"] == 8:

            data_customer = {
                "organization_name": supervisor["organization_name"],
                "identification_number": supervisor["identification_number"],
                "phone_number": supervisor["phone_number"],
            }

            customer = Customer.objects.filter(
                identification_number=data_customer["identification_number"]
            ).first()

            if customer is None:
                customer = Customer.objects.create(**data_customer)

            supervisors.remove(supervisor)
            break

    if customer:
        data["customer"] = customer.id

    if facility_type == "facility" and data.get("inspector") is None:
        data["inspector"] = _find_inspektor_shaffof_id(supervisors)

    if not UserAdditionalInformation.objects.filter(
        shaffof_id=data.get("inspector")
    ).exists():
        data["inspector"] = None

    supervisors = [s for s in supervisors if s["role"]["id"] != 3]

    if facility_type in ["registration", "re_registration", "commissioning"]:
        data["application_status"] = _convert_application_status(shaffof_status)
    else:
        data["status"] = _convert_facility_status(shaffof_status)

    create_serializer = FacilityShaffofCreateSerializer(data=data)

    create_serializer.is_valid(raise_exception=True)
    create_serializer.save()

    additional_payload = dict(create_serializer.data)

    facility_id = create_serializer.data.get("id")
    logger.info(f"Facility created - ID: {facility_id}, task_id: {task_id}")
    if blocks:
        created_blocks = []
        for block in blocks:
            block["facility"] = facility_id
            serializer_block = FacilityBlockSerializer(data=block)
            serializer_block.is_valid(raise_exception=True)
            serializer_block.save()
            created_blocks.append(serializer_block.data)
        additional_payload["blocks"] = created_blocks

    logger.info(f"No Created blocks for facility {facility_id}")
    if supervisors:
        created_supervisors = []
        for supervisor in supervisors:
            supervisor["facility"] = facility_id
            serializer_supervisor = FacilitySupervisorSerializer(data=supervisor)
            serializer_supervisor.is_valid(raise_exception=True)
            serializer_supervisor.save()
            created_supervisors.append(serializer_supervisor.data)
        additional_payload["supervisors"] = created_supervisors

        logger.info(
            f"Created {len(supervisors)} supervisors for facility {facility_id}"
        )
    logger.info(f"No Created supervisors for facility {facility_id}")

    LOG_TYPE_BY_FACILITY_TYPE = {
        "facility": Log.LogType.FACILITY,
        "registration": Log.LogType.REGISTRATION,
        "re_registration": Log.LogType.RE_REGISTRATION,
    }

    save_log(
        log_type=LOG_TYPE_BY_FACILITY_TYPE.get(
            facility_type,
            Log.LogType.FACILITY,
        ),
        method=Log.Method.POST,
        action=Log.Action.INTEGRATION,
        integration_name="Shaffof",
        payload={"data": [additional_payload]},
    )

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
    application_status = status_mapping.get(shaffof_status.get("id"))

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
    data = shaffof_data.get("data", {})
    blocks = data.pop("blocks", None)

    commissioning_application = CommissioningApplication.objects.filter(
        shaffof_id=data.get("id", None)
    ).first()

    old = None
    if commissioning_application:
        old = CommissioningApplicationSyncSerializer(
            instance=commissioning_application
        ).data

    statuses = {
        1: "new",
        3: "assign_object",
        4: "sent_to_organizations",
        5: "at_inspector",
        12: "at_operator",
        13: "boss_reviewing",
        20: "permit_issued",
        11: "sent_to_department",
        15: "inspection_rejected",
        9: "organization_rejected",
        10: "canceled",
    }

    status = statuses.get(data.get("status"), "new")

    payload = {
        **data,
        "task_id": task_id,
        "shaffof_id": int(data.get("id")),
        "status": status,
        "city": data.get("district"),
    }

    serializer = CommissioningApplicationSyncSerializer(data=payload)
    serializer.is_valid(raise_exception=True)

    application, created = CommissioningApplication.objects.update_or_create(
        shaffof_id=serializer.validated_data["shaffof_id"],
        defaults=serializer.validated_data,
    )

    new = CommissioningApplicationSyncSerializer(application).data

    if blocks:
        created_blocks = []
        for block in blocks:
            block["commissioning_application"] = application.id
            serializer_block = CommissioningApplicationBlockSerializer(data=block)
            serializer_block.is_valid(raise_exception=True)
            serializer_block.save()
            created_blocks.append(serializer_block.data)

        new["blocks"] = created_blocks

    if created:
        new["id"] = application.id
        save_log(
            log_type=Log.LogType.COMMISSIONING,
            method=Log.Method.POST,
            action=Log.Action.INTEGRATION,
            integration_name="Shaffof",
            payload={"data": [new]},
        )
    else:
        logger.info(old)
        logger.info(new)
        save_log(
            log_type=Log.LogType.COMMISSIONING,
            method=Log.Method.PATCH,
            action=Log.Action.INTEGRATION,
            integration_name="Shaffof",
            payload={
                "id": application.id,
                "values": make_payload_values_for_update(
                    old=old or {},
                    new=new,
                ),
            },
        )

    return application
