import requests
import os
from dotenv import load_dotenv
from django.core.cache import cache

load_dotenv()


class CameraTokenBussinessLogic:
    @staticmethod
    def get_camera_token():
        cached_token = cache.get("camera_stream_token")
        if cached_token:
            return cached_token

        appKey = os.getenv("CAMERA_APP_KEY")
        secretKey = os.getenv("CAMERA_SECRET_KEY")
        response = requests.post(
            url="https://isgp.hikcentralconnect.com/api/hccgw/platform/v1/token/get",
            json={
                "appKey": appKey,
                "secretKey": secretKey,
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

        cache.set(
            "camera_stream_token",
            response_token.json().get("data").get("appToken"),
            timeout=72000,
        )
        return response_token.json().get("data").get("appToken")
