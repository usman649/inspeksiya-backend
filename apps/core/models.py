from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.db import models
from django.utils.translation import gettext_lazy as _


class Event(CreatedUpdatedAbstractModel):
    title = models.CharField(max_length=255)
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    owner = models.ForeignKey(
        "authentication.User", related_name="events", on_delete=models.CASCADE
    )
    participants = models.ManyToManyField(
        "authentication.User", related_name="event_participants", blank=True
    )

    def __str__(self):
        return self.title


class Log(CreatedUpdatedAbstractModel):
    class LogType(models.TextChoices):
        INTEGRATION = "integration", _("Integration")
        FACILITY = "facility", _("Facility")
        REGISTRATION = "registration", _("Registration")
        RE_REGISTRATION = "re_registration", _("Re_registration")
        COMMISSIONING = "commissioning", _("Commissioning")
        CONCLUSION = "conclusion", _("Conclusion")
        USER = "user", _("User")
        AI_VIOLATION = "ai_violation", _("Ai_violation")
        OPERATOR_VIOLATION = "operator_violation", _("Operator_violation")
        EVENT = "event", _("Event")
        CONTRACT = "contract", _("Contract")
        VACATION = "vacation", _("Vacation")
        BODY_CAMERA = "body_camera", _("Body_camera")
        FACILITY_CAMERA = "facility_camera", _("Facility_camera")
        TABLET = "tablet", _("Tablet")

    class Method(models.TextChoices):
        GET = "get", _("GET")
        POST = "post", _("POST")
        PUT = "put", _("PUT")
        PATCH = "patch", _("PATCH")
        DELETE = "delete", _("DELETE")
        ERROR = "error", _("ERROR")

    class Action(models.TextChoices):
        ADD = "add", _("Add")
        UPDATE = "update", _("Update")
        DELETE = "delete", _("Delete")
        DETACH_INSPECTOR = "detach_inspector", _("Detach_inspector")
        SYNC_BODY_CAMERA = "sync_body_camera", _("Sync_body_camera")
        SHAFFOF_FACILITY = "shaffof_facility", _("Shaffof_facility")
        SHAFFOF_USER = "shaffof_user", _("Shaffof_user")
        ASSIGN_BODY_CAMERA = "assign_body_camera", _("Assign_body_camera")
        ASSIGN_TABLET = "assign_tablet", _("Assign_tablet")
        INTEGRATION_ERROR = "integration_error", _("Integration_error")
        INTEGRATION = "integration", _("Integration")

    user = models.ForeignKey(
        "authentication.User", on_delete=models.CASCADE, null=True, blank=True
    )
    log_type = models.CharField(choices=LogType.choices, default=LogType.FACILITY)
    method = models.CharField(choices=Method.choices, default=Method.POST)
    action = models.CharField(choices=Action.choices, default=Action.ADD)
    integration_name = models.CharField(max_length=255, null=True, blank=True)
    payload = models.JSONField(default=dict)

    def __str__(self):
        return str(self.id)
