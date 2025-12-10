from django.db import models
from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


class RegionChoices(models.TextChoices):
    TASHKENT_CITY = "tashkent_city", "Toshkent shahri"
    TASHKENT = "tashkent", "Toshkent viloyati"
    SAMARKAND = "samarkand", "Samarqand viloyati"
    FERGANA = "fergana", "Farg‘ona viloyati"
    ANDIJAN = "andijan", "Andijon viloyati"
    NAMANGAN = "namangan", "Namangan viloyati"
    BUKHARA = "bukhara", "Buxoro viloyati"
    NAVOI = "navoi", "Navoiy viloyati"
    KASHKADARYA = "kashkadarya", "Qashqadaryo viloyati"
    SURKHANDARYA = "surkhandarya", "Surxondaryo viloyati"
    JIZZAKH = "jizzakh", "Jizzax viloyati"
    SIRDARYA = "sirdarya", "Sirdaryo viloyati"
    KHOREZM = "khorezm", "Xorazm viloyati"
    QORAQALPOGISTON = "karakalpakstan", "Qoraqalpog‘iston Respublikasi"


class Region(CreatedUpdatedAbstractModel):
    name = models.CharField(max_length=255)
    shaffof_region_id = models.IntegerField(blank=True, null=True)
    region_choices = models.CharField(
        max_length=50, choices=RegionChoices.choices, null=True, blank=True
    )

    def __str__(self):
        return self.name

    class Meta:
        unique_together = ("region_choices",)
        ordering = ("-created_at",)


class City(CreatedUpdatedAbstractModel):
    region = models.ForeignKey(
        "object.Region", related_name="cities", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=255)
    shaffof_city_id = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class Facility(CreatedUpdatedAbstractModel):
    class FacilityStatusType(models.TextChoices):
        IN_PROCESS = "in_process", _("In_process")
        FREEZED = "freezed", _("Freezed")
        STOPPED = "stopped", _("Stopped")
        FINISHED = "finished", _("Finished")
        CANCELLED = "cancelled", _("Cancelled")

    class FacilityApplicationType(models.TextChoices):
        REGISTRATION = "registration", _("Registration")
        RE_REGISTRATION = "re_registration", _("Re_registration")
        COMMISSIONING = "commissioning", _("Commissioning")
        FACILITY = "facility", _("Facility")

    class FacilityApplicationStatusType(models.TextChoices):
        NEW = "new", _("New")
        INSPECTOR = "inspector", _("Inspector")
        REGISTER = "register", _("Register")
        ACCEPTED = "accepted", _("Accepted")
        REJECTED = "rejected", _("Rejected")
        CANCELLED = "cancelled", _("Cancelled")
        INSPECTOR_DIRECTOR = "inspector_director", _("Inspector_director")

    facility_application_type = models.CharField(
        choices=FacilityApplicationType.choices,
        default=FacilityApplicationType.FACILITY,
    )
    inspector = models.ForeignKey(
        "authentication.User", on_delete=models.SET_NULL, blank=True, null=True
    )
    region = models.ForeignKey(
        "object.Region",
        related_name="facilities_region",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    city = models.ForeignKey(
        "object.City",
        related_name="facilities_city",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    shaffof_id = models.IntegerField(blank=True, null=True)
    task_id = models.CharField(max_length=255, blank=True, null=True)

    status = models.CharField(
        choices=FacilityStatusType.choices,
        default=FacilityStatusType.IN_PROCESS,
    )

    application_status = models.CharField(
        choices=FacilityApplicationStatusType.choices,
        default=FacilityApplicationStatusType.NEW,
    )

    name = models.TextField(blank=True, null=True)
    object_name = models.CharField(blank=True, null=True)
    payment_deadline = models.CharField(max_length=255, blank=True, null=True)
    deadline = models.CharField(max_length=255, blank=True, null=True)
    cadastral_number = models.CharField(max_length=255, blank=True, null=True)
    construction_works = models.CharField(max_length=255, blank=True, null=True)
    location_building = models.CharField(max_length=255, blank=True, null=True)
    number_protocol = models.CharField(max_length=255, blank=True, null=True)
    reestr_number = models.CharField(max_length=255, blank=True, null=True)
    total_price = models.CharField(max_length=255, blank=True, null=True)
    price_supervision_service = models.CharField(max_length=255, blank=True, null=True)
    lat = models.CharField(blank=True, null=True)
    long = models.CharField(blank=True, null=True)
    stir = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=255, blank=True, null=True)
    cost = models.CharField(max_length=255, blank=True, null=True)
    rekvizit = models.JSONField(blank=True, null=True)
    inspector_comment = models.TextField(blank=True, null=True)
    object_type = models.JSONField(blank=True, null=True)
    difficulty_category = models.JSONField(blank=True, null=True)
    funding_source = models.JSONField(blank=True, null=True)
    sphere = models.JSONField(blank=True, null=True)
    statistics = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.name or ""

    class Meta:
        ordering = ("-created_at",)


class FacilitySupervisors(CreatedUpdatedAbstractModel):
    shaffof_id = models.IntegerField(default=0)
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="supervisors"
    )
    fish = models.CharField(max_length=255, blank=True, null=True)
    phone_number = models.CharField(max_length=255, blank=True, null=True)
    organization_name = models.CharField(max_length=255, blank=True, null=True)
    identification_number = models.CharField(max_length=255, blank=True, null=True)
    role = models.JSONField(blank=True, null=True)


class FacilityBlocks(CreatedUpdatedAbstractModel):
    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="blocks",
        null=True,
        blank=True,
    )
    commissioning_application = models.ForeignKey(
        "object.CommissioningApplication",
        on_delete=models.CASCADE,
        related_name="commissioning_application_blocks",
        null=True,
        blank=True,
    )
    shaffof_block_id = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    type = models.JSONField(blank=True, null=True)
    floor = models.CharField(max_length=255, blank=True, null=True)
    construction_area = models.CharField(max_length=255, blank=True, null=True)
    height = models.CharField(max_length=255, blank=True, null=True)
    length = models.CharField(max_length=255, blank=True, null=True)
    end_date = models.CharField(max_length=255, blank=True, null=True)


class FacilityFile(CreatedUpdatedAbstractModel):
    class DocType(models.TextChoices):
        VERDICT = "verdict", _("Verdict")
        APZ = "apz", _("Apz")
        PROJECT = "project", _("Project")
        PLAN = "plan", _("Plan")

    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="files"
    )
    doc_type = models.CharField(choices=DocType.choices, default=DocType.VERDICT)
    file = models.FileField(upload_to="facility/")

    def __str__(self):
        return self.doc_type

    class Meta:
        ordering = ("-created_at",)


class Organization(CreatedUpdatedAbstractModel):
    class OrganizationType(models.TextChoices):
        BUILDING = "building", _("Building")
        PLANNER = "planner", _("Planner")

    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="responsible_organizations",
        blank=True,
        null=True,
    )
    type = models.CharField(
        choices=OrganizationType.choices, default=OrganizationType.PLANNER
    )
    name = models.CharField(max_length=255)
    inn = models.CharField(
        max_length=9,
        validators=[RegexValidator(r"^\d{9}$", message="INN must be 9 digets")],
    )
    address = models.CharField(max_length=255)
    director_full_name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class Conclution(CreatedUpdatedAbstractModel):
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="conclution_inspector",
    )
    compliance = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        related_name="conclution_compliance",
        blank=True,
        null=True,
    )
    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.SET_NULL,
        null=True,
        related_name="conclution_facility",
    )
    comment = models.TextField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    is_viewed = models.BooleanField(default=False)

    def __str__(self):
        return str(self.id)


class CommissioningApplication(CreatedUpdatedAbstractModel):
    class CommissioningApplicationStatus(models.TextChoices):
        NEW = "new", _("New")
        ASSIGN_OBJECT = "assign_object", _("Assign_object")
        SENT_TO_ORGANIZATION = "sent_to_organizations", _("Sent_to_organizations")
        AT_INSPECTOR = "at_inspector", _("At_inspector")
        AT_OPERATOR = "at_operator", _("At_operator")
        BOSS_REVIEWING = "boss_reviewing", _("Boss_reviewing")
        PERMIT_ISSUED = "permit_issued", _("Permit_issued")
        SENT_TO_DEPARTMENT = "sent_to_department", _("Sent_to_department")
        INSPECTION_REJECTED = "inspection_rejected", _("Inspection_rejected")
        ORGANIZATION_REJECTED = "organization_rejected", _("Organization_rejected")
        CANCELED = "canceled", _("Canceled")

    class CommissioningApplicationApiType(models.TextChoices):
        MYGOV = "mygov", _("Mygov")

    name = models.TextField(blank=True, null=True)
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="commissioning_application_inspector",
    )
    status = models.CharField(
        choices=CommissioningApplicationStatus.choices,
        default=CommissioningApplicationStatus.NEW,
    )
    shaffof_id = models.IntegerField(null=True, blank=True)
    task_id = models.CharField(max_length=255, blank=True, null=True)
    object_task_id = models.IntegerField()
    api_type = models.CharField(
        choices=CommissioningApplicationApiType.choices,
        default=CommissioningApplicationApiType.MYGOV,
    )
    region = models.ForeignKey(
        "object.Region",
        related_name="commissioning_application_region",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    city = models.ForeignKey(
        "object.City",
        related_name="commissioning_application_city",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    object_id = models.IntegerField(null=True, blank=True)
    customer = models.CharField(max_length=255, null=True, blank=True)
    customer_inn = models.CharField(max_length=255, null=True, blank=True)
    property_owner = models.CharField(max_length=255, null=True, blank=True)
    propertry_tin = models.CharField(max_length=255, null=True, blank=True)
    expire_date = models.DateTimeField(null=True, blank=True)
    expired = models.IntegerField(null=True, blank=True)
    current_node = models.CharField(max_length=255, null=True, blank=True)
    building_cadastral = models.CharField(max_length=255, null=True, blank=True)
    building_address = models.CharField(max_length=255, null=True, blank=True)
    building_name = models.CharField(max_length=255, null=True, blank=True)
    building_type_name = models.CharField(max_length=255, null=True, blank=True)
    user_type = models.CharField(max_length=255, null=True, blank=True)
    cadastral_passport_object_file = models.CharField(
        max_length=255, null=True, blank=True
    )
    cadastral_passport_object = models.CharField(max_length=255, null=True, blank=True)
    ownership_document = models.CharField(max_length=255, null=True, blank=True)
    act_acceptance_customer_file = models.CharField(
        max_length=255, null=True, blank=True
    )
    declaration_conformity_file = models.CharField(
        max_length=255, null=True, blank=True
    )
    conclusion_approved_planning_file = models.CharField(
        max_length=255, null=True, blank=True
    )
    number_conclusion_project = models.CharField(max_length=255, null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    expiry_day = models.IntegerField(null=True, blank=True)
    object = models.JSONField(null=True, blank=True)
    monitoring = models.JSONField(null=True, blank=True)

    def __str__(self):
        return str(self.id)
