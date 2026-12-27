from django import forms
from django.contrib import admin
from .models import Device, CommandAuditLog

class DeviceAdminForm(forms.ModelForm):
    raw_password = forms.CharField(widget=forms.PasswordInput, required=False)
    raw_secret = forms.CharField(widget=forms.PasswordInput, required=False)
    class Meta:
        model = Device
        fields = ['hostname', 'ip_address', 'vendor', 'port', 'username', 'site_location', 'is_active']
    def save(self, commit=True):
        d = super().save(commit=False)
        if self.cleaned_data.get('raw_password'):
            d.set_password(self.cleaned_data['raw_password'])
        elif not d.encrypted_password:
            d.set_password('changeme')
        if self.cleaned_data.get('raw_secret'):
            d.set_secret(self.cleaned_data['raw_secret'])
        if commit:
            d.save()
        return d

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    form = DeviceAdminForm
    list_display = ('hostname', 'ip_address', 'vendor', 'site_location', 'is_active')

@admin.register(CommandAuditLog)
class CommandAuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'device', 'generated_command', 'status', 'execution_time_ms')
