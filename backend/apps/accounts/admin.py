
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group

from unfold.admin import ModelAdmin
from unfold.decorators import display
from unfold.forms import (
    AdminPasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)

from .models import PatientProfile, User


try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    list_display = (
        "user_header",
        "role_badge",
        "is_active",
        "date_joined",
    )

    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("username", "email")

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "MediFind Information",
            {
                "fields": ("role",),
            },
        ),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "MediFind Information",
            {
                "fields": ("role",),
            },
        ),
    )

    @display(description="User", header=True)
    def user_header(self, obj):
        initials = (obj.username[:2] or "U").upper()
        return obj.username, obj.email or "No email", initials

    @display(
        description="Role",
        label={
            "ADMIN": "danger",
            "REPRESENTATIVE": "info",
            "PATIENT": "success",
        },
    )
    def role_badge(self, obj):
        return obj.role


@admin.register(PatientProfile)
class PatientProfileAdmin(ModelAdmin):
    list_display = (
        "user",
        "preferred_ownership",
        "preferred_distance_km",
        "created_at",
    )

    search_fields = ("user__username", "user__email")
    list_filter = ("preferred_ownership",)
