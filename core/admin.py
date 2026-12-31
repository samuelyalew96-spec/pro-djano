from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()

if not admin.site.is_registered(User):
    @admin.register(User)
    class NetMindUserAdmin(UserAdmin):
        fieldsets = UserAdmin.fieldsets + (('NetMind role', {'fields': ('role',)}),)
        add_fieldsets = UserAdmin.add_fieldsets + (('NetMind role', {'fields': ('role',)}),)
