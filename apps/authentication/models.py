from apps.abstraction import CreatedUpdatedAbstractModel
from django.db import models

from apps.authentication.api.v1.business_logic.user_manager import UserManager
from django.utils.translation import gettext_lazy as _


class User(CreatedUpdatedAbstractModel):
    class UserRoles(models.TextChoices):
        HR = "hr", _("HR")
        OPERATOR = "operator", _("Operator")
        SUPERADMIN = "superadmin", _("Superadmin")
        INSPECTOR = "inspector", _("Inspector")

    username = models.CharField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    full_name = models.CharField(max_length=255)
    role = models.CharField(
        max_length=15, choices=UserRoles.choices, default=UserRoles.OPERATOR
    )
    phone_number = models.CharField(max_length=14, unique=True)
    is_active = models.BooleanField(default=True)

    objects = UserManager()

    def __str__(self):
        return self.username

    @property
    def is_authenticated(self):
        return self.is_active
