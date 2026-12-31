from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model
from .models import Device, CommandAuditLog, CommandLog


User = get_user_model()


if not admin.site.is_registered(User):
    @admin.register(User)
    class NetMindUserAdmin(UserAdmin):
        fieldsets = UserAdmin.fieldsets + (
            ('NetMind role', {'fields': ('role',)}),
        )
        add_fieldsets = UserAdmin.add_fieldsets + (
            ('NetMind role', {'fields': ('role',)}),
        )

class DeviceAdminForm(forms.ModelForm):
    raw_password = forms.CharField(
        label='Enable/login password',
        widget=forms.PasswordInput(render_value=False),
        required=False,
        help_text='Enter a plaintext password to encrypt it before saving.',
    )
    raw_secret = forms.CharField(
        label='Enable secret',
        widget=forms.PasswordInput(render_value=False),
        required=False,
        help_text='Optional device enable secret. It is encrypted before saving.',
    )
    class Meta:
        model = Device
        fields = ['name', 'host', 'device_type', 'port', 'username', 'protected_interfaces', 'site_location', 'is_active']
    def save(self, commit=True):
        d = super().save(commit=False)
        if self.cleaned_data.get('raw_password'):
            d.set_password(self.cleaned_data['raw_password'])
        elif not d.password_enc:
            d.set_password('changeme')
        if self.cleaned_data.get('raw_secret'):
            d.set_secret(self.cleaned_data['raw_secret'])
        if commit:
            d.save()
        return d

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    form = DeviceAdminForm
    list_display = ('name', 'host', 'device_type', 'site_location', 'is_active')
    list_filter = ('device_type', 'is_active')
    search_fields = ('name', 'host', 'site_location')

@admin.register(CommandAuditLog)
class CommandAuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'device', 'risk', 'status')
    list_filter = ('status', 'device')
    search_fields = ('prompt', 'output')
    readonly_fields = (
        'user',
        'device',
        'prompt',
        'commands',
        'risk',
        'status',
        'output',
        'approved_by',
        'created_at',
    )
