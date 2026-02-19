from django.contrib import admin
from django import forms
from django.utils import timezone
from apps.authentication.models import (
    User,
    UserAdditionalInformation,
    Attendance,
    EmploymentContract,
)
from django.core.exceptions import ValidationError
from apps.object.models import (
    City,
    Region,
    Organization,
    Facility,
    FacilityFile,
    Conclution,
    FacilityBlocks,
    FacilitySupervisors,
    CommissioningApplication,
    Customer,
)
from apps.core.models import Event, Log
from apps.device.models import (
    BodyCamera,
    Camera,
    Tablet,
    Image,
    TabletData,
    CameraVPN,
    CameraVPNPeer,
    CameraVPNUrl,
    CameraVPNOperator
)
from apps.violation.models import Violation, OperatorViolation
from apps.admin_panel.filter import FacilityTypeGroupFilter


@admin.register(Conclution)
class ConclutionsAdmin(admin.ModelAdmin):
    list_display = ["id", "inspector", "facility", "created_at", "ended_at"]
    autocomplete_fields = ["inspector", "facility", "compliance"]
    search_fields = ["inspector__name", "facility__name"]


@admin.register(EmploymentContract)
class EmploymentContractAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "created_at"]


@admin.register(Violation)
class ViolationAdmin(admin.ModelAdmin):
    list_display = ["id", "facility", "created_at"]
    autocomplete_fields = ["facility", "inspector"]
    search_fields = ["facility__name", "id"]


@admin.register(BodyCamera)
class BodyCameraAdmin(admin.ModelAdmin):
    list_display = ["id", "inspector", "device_no"]
    autocomplete_fields = ["inspector"]
    search_fields = ["device_no"]


@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ["id", "facility", "device_no", "is_active"]
    autocomplete_fields = ["facility"]
    search_fields = ["name", "facility__name"]


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ["id", "image"]
    search_fields = ["camera__name", "camera__facility__name"]
    autocomplete_fields = ["camera"]


class UserAdditionalInformationInline(admin.TabularInline):
    model = UserAdditionalInformation
    extra = 0


class FacilityBlockInline(admin.TabularInline):
    model = FacilityBlocks
    extra = 0


class FacilitySupervisorsInline(admin.TabularInline):
    model = FacilitySupervisors
    extra = 0


class AttendanceAdminForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()
        user = cleaned_data.get("user")
        attendance_date = cleaned_data.get("date") or timezone.now()

        if (
            Attendance.objects.filter(user=user, date=attendance_date)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise ValidationError(
                message="{} sanasida bu foydalanuvchi "
                "uchun attendance allaqachon yaratilgan.".format(attendance_date.date())
            )

        return cleaned_data


class UserAttendanceInline(admin.TabularInline):
    model = Attendance
    form = AttendanceAdminForm
    extra = 0


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id", "username", "phone_number", "role", "is_active"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["username", "phone_number"]
    autocomplete_fields = ["region", "city"]
    inlines = [UserAdditionalInformationInline, UserAttendanceInline]


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]
    autocomplete_fields = ["region"]


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "type", "address", "director_full_name"]
    search_fields = ["name", "facility__name", "director_full_name"]
    autocomplete_fields = ["facility"]


@admin.register(FacilityFile)
class FacilityFileAdmin(admin.ModelAdmin):
    list_display = ["id", "doc_type"]
    search_fields = ["doc_type", "facility__name"]
    autocomplete_fields = ["facility"]


class FacilityFileTabularInline(admin.TabularInline):
    model = FacilityFile
    extra = 0


class OrganizationTabularInline(admin.TabularInline):
    model = Organization
    extra = 0


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "name",
    ]
    list_filter = [
        FacilityTypeGroupFilter,
    ]
    search_fields = ["name"]
    autocomplete_fields = ["city", "inspector", "region"]
    inlines = [
        FacilityFileTabularInline,
        OrganizationTabularInline,
        FacilityBlockInline,
        FacilitySupervisorsInline,
    ]


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "date",
    ]
    search_fields = ["title", "date"]
    list_filter = ["date", "created_at"]
    autocomplete_fields = ["owner", "participants"]


@admin.register(Tablet)
class TabletAdmin(admin.ModelAdmin):
    list_display = ["id", "inspector", "name", "device_no", "tablet_type"]
    list_filter = ["created_at", "tablet_type", "inspector"]
    search_fields = ["name", "device_no", "inspector"]
    autocomplete_fields = ["inspector"]


@admin.register(OperatorViolation)
class OperatorViolationAdmin(admin.ModelAdmin):
    list_display = ["id", "inspector", "facility", "operator_violation_type"]
    list_filter = ["operator_violation_type"]
    search_fields = [
        "inspector__full_name",
        "facility__name",
    ]
    autocomplete_fields = ["inspector", "facility"]


@admin.register(CommissioningApplication)
class CommissioningApplicationAdmin(admin.ModelAdmin):
    list_display = ["id", "customer", "status"]
    list_filter = ["status"]


admin.site.register(FacilityBlocks)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id", "phone_number", "identification_number", "organization_name")
    search_fields = ("id", "phone_number", "identification_number", "organization_name")


@admin.register(TabletData)
class TabletData(admin.ModelAdmin):
    list_display = ("id", "device_id", "battery_percentage", "connection_status")
    list_filter = ("connection_status",)
    search_fields = ("device_id",)


@admin.register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = ("id", "method", "action")
    list_filter = ("method", "action")


@admin.register(CameraVPN)
class CameraVPNAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "facility")
    list_filter = ("camera_vpn_peer", )
    search_fields = ("name",)


@admin.register(CameraVPNPeer)
class CameraVPNPeerAdmin(admin.ModelAdmin):
    list_display = ("id", "allowed_ip", "endpoint")


@admin.register(CameraVPNUrl)
class CameraVPNUrlAdmin(admin.ModelAdmin):
    list_display = ("id", "camera_vpn_type", "url")
    list_filter = ("camera_vpn_type", )


@admin.register(CameraVPNOperator)
class CameraVPNOperatorAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "address", "is_active")
    list_filter = ("user", "is_active")