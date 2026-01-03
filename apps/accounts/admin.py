from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from modeltranslation.admin import TranslationAdmin
from django.utils.translation import get_language

from .models import User, Education


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "first_name", "last_name", "is_staff")
    ordering = ("email",)
    search_fields = ("email", "first_name", "last_name")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "phone", "education", "degree", "university", "role")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login",)}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "first_name", "last_name", "phone", "education", "degree", "university", "password1",
                       "password2", "is_staff", "is_active"),
        }),
    )


@admin.register(Education)
class EducationAdmin(TranslationAdmin):
    list_display = ("get_name", "created_at")
    list_filter = ("created_at",)

    def get_name(self, obj):
        current_language = get_language()
        if current_language == "uz":
            return obj.name_uz
        elif current_language == "ru":
            return obj.name_ru
        return obj.name
