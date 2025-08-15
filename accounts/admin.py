from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from .models import User, OtpCode


@admin.register(OtpCode)
class OtpCodeAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'code', 'created_at')


class UserAdmin(BaseUserAdmin):
    model = User

    list_display = (
        "phone_number",
        "email",
        "full_name",
        "is_admin",
        "is_active",
        "is_superuser",
        "last_login",
    )
    list_filter = ("is_admin", "is_active", "is_superuser")
    search_fields = ("phone_number", "email", "full_name")
    ordering = ("full_name",)
    filter_horizontal = ("groups", "user_permissions")

    fieldsets = (
        ("اطلاعات شخصی", {"fields": ("phone_number", "email", "full_name", "password")}),
        (
            "دسترسی‌ها",
            {
                "fields": (
                    "is_admin",
                    "is_active",
                    "is_superuser",
                    "last_login",
                    "groups",
                    "user_permissions",
                )
            },
        ),
    )

    add_fieldsets = (
        (
            "ایجاد کاربر جدید",
            {
                "classes": ("wide",),
                "fields": (
                    "phone_number",
                    "email",
                    "full_name",
                    "password1",
                    "password2",
                    "is_active",
                ),
            },
        ),
    )

    readonly_fields = ("last_login",)

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        readonly += ["is_superuser", "is_admin", "is_active"]
        if request.user.is_superuser:
            # اگر سوپریوزر هست، فقط last_login خواندنی باشه
            return list(super().get_readonly_fields(request, obj)) + ["last_login"]
        return readonly

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if not request.user.is_superuser:
            new_fieldsets = []
            for name, opts in fieldsets:
                if name == "دسترسی‌ها":
                    opts = {
                        "fields": ("is_admin", "is_active", "is_superuser", "last_login")
                    }
                new_fieldsets.append((name, opts))
            return new_fieldsets
        return fieldsets


admin.site.register(User, UserAdmin)
