import requests
import os
from dotenv import load_dotenv

load_dotenv()


class DeviceBusinessLogic:
    @staticmethod
    def status_service(jsession, status):
        return_data = (
            "{}StandardApiAction_getDeviceOlStatus.action?jsession={}&status={}"
        ).format(os.getenv("BASE_URL", ""), jsession, status)
        response_data = requests.get(url=return_data).json().get("onlines")
        return response_data

    @staticmethod
    def login_service():
        account = os.getenv("USERNAME")
        password = os.getenv("PASSWORD")
        url = (
            f"{os.getenv("BASE_URL", "")}StandardApiAction_login.action"
            "?account={}&password={}"
        ).format(account, password)
        response = requests.get(url, timeout=30)
        data = response.json()
        jsession = data.get("jsession")
        return jsession

    @staticmethod
    def locations_service(jsession):
        return_data = ("{}StandardApiAction_vehicleStatus.action?jsession={}").format(
            os.getenv("BASE_URL", ""), jsession
        )
        response = requests.get(url=return_data).json()
        response_data = response.get("infos")
        return response_data

    @staticmethod
    def tracking_service(device_no, start_time, end_time):
        try:
            return_data = (
                "{}StandardApiAction_queryTrackDetail.action?devIdno={}"
                "&begintime={}&endtime={}"
            ).format(os.getenv("BASE_URL", ""), device_no, start_time, end_time)
            response = requests.get(url=return_data)
        except requests.Timeout:
            return []

        if not response.json().get("tracks"):
            return []

        response_data = response.json().get("tracks")
        return response_data
