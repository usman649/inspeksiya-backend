from django.contrib import admin
from apps.authentication.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id", "username", "phone_number", "is_active"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["username", "phone_number"]
