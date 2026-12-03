from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import User


@admin.register(User)
class LibraryUserAdmin(UserAdmin):
    fieldsets = (*UserAdmin.fieldsets, ("Library access", {"fields": ("role", "full_name")}))
    add_fieldsets = (*UserAdmin.add_fieldsets, ("Library access", {"fields": ("role", "full_name")}))
