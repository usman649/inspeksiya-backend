import requests
import os
from dotenv import load_dotenv
from apps.core.exceptions import (
    BodyCameraServiceLoginException,
    BodyCameraServiceLocationException,
    BodyCameraTrackingException,
    BodyCameraGetException,
)

load_dotenv()


class DeviceBusinessLogic:
    @staticmethod
    def login_service():
        account = os.getenv("USERNAME")
        password = os.getenv("PASSWORD")
        base_url = os.getenv("BASE_URL", "")

        url = (
            f"{base_url}StandardApiAction_login.action"
            f"?account={account}&password={password}"
        )

        try:
            response = requests.get(url, timeout=1)
            data = response.json()
            return data.get("jsession")

        except Exception:
            raise BodyCameraServiceLoginException()

    @staticmethod
    def locations_service(jsession, device_nos):
        if not device_nos:
            return []

        url = (
            f"{os.getenv('BASE_URL', '')}StandardApiAction_vehicleStatus.action"
            f"?jsession={jsession}&vehiIdno={device_nos}"
        )

        try:
            response = requests.get(url, timeout=3)
            data = response.json()
            return data.get("infos", [])

        except Exception:
            raise BodyCameraServiceLocationException()

    @staticmethod
    def tracking_service(device_no, start_time, end_time):
        return_data = (
            "{}StandardApiAction_queryTrackDetail.action?devIdno={}"
            "&begintime={}&endtime={}"
        ).format(os.getenv("BASE_URL", ""), device_no, start_time, end_time)

        try:
            response = requests.get(url=return_data, timeout=15)
            response_data = response.json().get("tracks", [])
            return response_data
        except Exception:
            raise BodyCameraTrackingException()

    @staticmethod
    def get_all_devices_service(jsession):
        url = (
            f"{os.getenv("BASE_URL", "")}StandardApiAction_getDeviceByVehicle.action?"
            f"jsession={jsession}"
        )
        try:
            response = requests.get(url=url)
            response_data = response.json().get("devices")
            return response_data
        except Exception:
            return BodyCameraGetException()
