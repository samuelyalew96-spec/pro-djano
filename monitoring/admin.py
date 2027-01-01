from django.contrib import admin

from .models import Alert, ConfigBackup, MonitorPolicy


@admin.register(MonitorPolicy)
class MonitorPolicyAdmin(admin.ModelAdmin):
    list_display = ('device', 'auto_enable')


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('device', 'key', 'severity', 'resolved', 'created_at')
    list_filter = ('severity', 'resolved')


@admin.register(ConfigBackup)
class ConfigBackupAdmin(admin.ModelAdmin):
    list_display = ('device', 'sha256', 'created_at')
    readonly_fields = ('content_enc', 'sha256', 'created_at')
