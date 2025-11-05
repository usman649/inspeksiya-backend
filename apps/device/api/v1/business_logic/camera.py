import requests


class CameraTokenBussinessLogic:
    @staticmethod
    def get_camera_token():
        response = requests.post(
            url="https://isgp.hikcentralconnect.com/api/hccgw/platform/v1/token/get",
            json={
                "appKey": "ziZ0XpqcFTwqpWOH6KwDW0AVd8dTLpuv",
                "secretKey": "UX4PhBi6LjYp3fSeclAONh4iZekAkAyi",
            },
        )
        if response.status_code != 200:
            return response.json()
        token = response.json().get("data").get("accessToken")
        response_token = requests.get(
            url="https://isgp.hikcentralconnect.com/api/hccgw/platform/v1/"
            "streamtoken/get",
            headers={"Content-Type": "application/json", "Token": token},
        )
        if response_token.status_code != 200:
            return response_token.json()
        return response_token.json().get("data").get("appToken")
