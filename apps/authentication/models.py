import os

from django.contrib.auth.hashers import check_password, make_password, identify_hasher
from django.utils import timezone

from apps.abstraction import CreatedUpdatedAbstractModel
from django.db import models

from apps.authentication.api.v1.business_logic.user_manager import UserManager
from django.utils.translation import gettext_lazy as _


class User(CreatedUpdatedAbstractModel):
    class UserRoles(models.TextChoices):
        HR = "hr", _("HR")
        REPUBLIC_HR = "republic_hr", _("Republic HR")
        REPUBLIC_OPERATOR = "republic_operator", _("Republic Operator")
        OPERATOR = "operator", _("Operator")
        SUPERADMIN = "superadmin", _("Superadmin")
        INSPECTOR = "inspector", _("Inspector")
        REPUBLIC_INSPECTOR = "republic_inspector", _("Republic Inspector")
        COMPLAINANT = "complainant", _("Complainant")
        REPUBLIC_COMPLAINANT = "republic_complainant", _("Republic Complainant")

    region = models.ForeignKey(
        "object.Region",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_region",
    )
    city = models.ForeignKey(
        "object.City",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_city",
    )

    username = models.CharField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    full_name = models.CharField(max_length=255)
    role = models.CharField(
        max_length=50, choices=UserRoles.choices, default=UserRoles.OPERATOR
    )
    phone_number = models.CharField(max_length=14, unique=True)
    is_active = models.BooleanField(default=True)

    objects = UserManager()

    def __str__(self):
        return self.username

    @property
    def is_authenticated(self):
        return self.is_active

    def set_password(self, raw_password: str) -> None:
        self.password = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.password)

    def get_role(self) -> str:
        return self.role

    def save(self, *args, **kwargs):
        if self.password:
            try:

                identify_hasher(self.password)
            except Exception:
                self.set_password(self.password)
        super().save(*args, **kwargs)


class UserAdditionalInformation(CreatedUpdatedAbstractModel):
    user = models.OneToOneField(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="user_additional_informations",
    )

    shaffof_id = models.IntegerField()
    organization_name = models.CharField(max_length=255)
    pinfl = models.CharField(max_length=14)


def attendance_image_path(instance, filename):
    today = timezone.now()
    filename_base, filename_ext = os.path.splitext(filename)
    filename = f"{instance.user.id}_{today}{filename_ext}"
    return (
        f"attendance_images/{today.year}/{today.month:02d}/{today.day:02d}/{filename}"
    )


class Attendance(CreatedUpdatedAbstractModel):
    user = models.ForeignKey(
        "authentication.User", on_delete=models.PROTECT, related_name="user_attendance"
    )
    date = models.DateField(auto_now_add=True)
    longitude = models.FloatField()
    latitude = models.FloatField()
    location_name = models.CharField(max_length=255, null=True, blank=True)
    image = models.FileField(upload_to=attendance_image_path, null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("user", "date")


class EmploymentContract(CreatedUpdatedAbstractModel):
    class EmploymentContractTypes(models.TextChoices):
        main = "main", _("Main")
        substitute = "substitute", _("Substitute")

    user = models.ForeignKey(
        "authentication.User", on_delete=models.PROTECT, related_name="user_contracts"
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    start_date_work = models.DateField()
    order_number = models.CharField(max_length=255)
    order_date = models.DateField()
    contract_type = models.CharField(
        max_length=255,
        choices=EmploymentContractTypes.choices,
        default=EmploymentContractTypes.main,
    )
    rate = models.FloatField(default=0)

    file = models.FileField(
        upload_to="contracts/%Y/%m/",
        verbose_name=_("Attached File"),
        blank=True,
        null=True,
    )
    is_end_time = models.BooleanField(default=False)

    def __str__(self):
        return (
            f"Employment Contract {self.order_number}, "
            f"{self.start_date}, {self.end_date}"
        )


class UniversalDocument(CreatedUpdatedAbstractModel):
    class DocumentType(models.TextChoices):
        REFERENCE = "reference", _("Reference / Certificate")
        UNPAID_LEAVE = "unpaid_leave", _("Unpaid Leave (Without Salary)")
        VACATION = "vacation", _("Paid Leave / Vacation")
        BUSINESS_TRIP = "business_trip", _("Business Trip / Official Travel")

    user = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="documents",
    )
    doc_type = models.CharField(
        max_length=20,
        choices=DocumentType.choices,
    )
    reason = models.TextField(
        blank=True,
        null=True,
    )
    start_date = models.DateField()
    end_date = models.DateField(
        blank=True,
        null=True,
    )
    file = models.FileField(
        upload_to="documents/%Y/%m/%d/",
        verbose_name=_("Attached File"),
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.user.full_name} - {self.get_doc_type_display()}"

    class Meta:
        ordering = ["-start_date"]
