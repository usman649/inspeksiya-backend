import requests


class FacilitySyncCreateUpdateBusinessLogic:
    @staticmethod
    def check_object(facility_id):
        return \
            {
                "city": {
                    "name": "Nurafshon shahar",
                    "shaffof_city_id": 1,
                    "region": {
                        "name": "Toshkent viloyati",
                        "shaffof_region_id": 1
                    }
                },
                "inspector": {
                  "username": "inspector_1",
                  "full_name": "Aliyev Jasur",
                  "phone_number": "+998901234567",
                  "role": "inspector"
                },
                "name": "Toshkent viloyati Nurafshon shahar 'Guzar' MFY I.Karimov ko‘chasida 'Umumiy ovqatlanish' binosi qurilishi",
                "square": 0.0,
                "storeys_number": 0,
                "facility_ownership": "government",
                "facility_type": "other",
                "latitude": 41.015392,
                "longitude": 69.281097,
                "address": "Toshkent viloyati, Nurafshon shahar, I.Karimov ko‘chasi",
                "status": "in_process"
            }

