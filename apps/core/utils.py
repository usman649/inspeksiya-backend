from rest_framework.pagination import PageNumberPagination
from apps.core.api.v1.serializers.log import LogSerializer
from apps.core.models import Log

class BackendPageNumberPagination(PageNumberPagination):
    page_size_query_param = "page_size"


def save_log(log_type: Log.LogType, method: Log.Method, action: Log.Action, payload: dict, user=None, integration_name=None):
    data = {
        "log_type": log_type,
        "method"  : method,
        "action"  : action,
        "user"    : user,
        "payload" : payload,  
        "integration_name": integration_name
    }
    if method in ["put", "patch"] and len(payload.get("values", [])) == 0:
        return

    log_serializer = LogSerializer(data=data)
    if log_serializer.is_valid():
        log_serializer.save()
    else:
        print(log_serializer.errors)


def make_payload_values_for_update(old, new):
    result = []
    for key, value in new.items():
        if value != old[key]:
            result.append(
                {
                    "field_name": key,
                    "old": old[key],
                    "new": value
                }
            )
    return result
