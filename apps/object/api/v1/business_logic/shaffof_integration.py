import requests
import os
from dotenv import load_dotenv

load_dotenv()


class ShaffofFacilityApplicationBusinessLogic:
    @staticmethod
    def get_applications_facilities(type_, task_id):
        url = f"{os.getenv('SHAFFOF_BASE_URL', '')}\
            api/v1/request/gasn-get-operator-data?type={type_}&task_id={task_id}"
        username = os.getenv("SHAFFOF_USERNAME")
        password = os.getenv("SHAFFOF_PASSWORD")
        auth = (username, password)
        response = requests.post(url, auth=auth)
        data = response.json()
        return data
