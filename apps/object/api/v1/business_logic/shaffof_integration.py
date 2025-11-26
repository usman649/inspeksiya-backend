import requests
import os
from dotenv import load_dotenv

load_dotenv()


class ShaffofFacilityApplicationBusinessLogic:
    @staticmethod
    def get_applications_facilities(type_, task_id, self):
        base_url = os.getenv("SHAFFOF_BASE_URL", "")
        url = (
            f"{base_url}api/v1/request/gasn-get-operator-data"
            f"?type={type_}&task_id={task_id}"
        )
        username = os.getenv("SHAFFOF_API_LOGIN")
        password = os.getenv("SHAFFOF_API_PASSWORD")
        auth = (username, password)
        response = requests.post(url, auth=auth)

        try:
            data = response.json()
        except Exception as e:
            print("retrying-2...")
            raise self.retry(exc=e, countdown=60 * self.request.retries)

        return response.status_code, data
