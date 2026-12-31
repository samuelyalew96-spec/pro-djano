from django.contrib.auth import get_user_model
from django.test import TestCase
from django.contrib import admin

from .models import Device, CommandAuditLog, CommandLog
from .admin import DeviceAdminForm

User = get_user_model()


class DeviceEncryptionTests(TestCase):
    def test_password_and_secret_are_encrypted(self):
        device = Device(
            hostname='edge-1',
            ip_address='192.0.2.10',
            vendor='cisco_ios',
            port=22,
            username='netadmin',
        )
        device.set_password('login-secret')
        device.set_secret('enable-secret')
        device.save()

        reloaded = Device.objects.get(pk=device.pk)
        self.assertEqual(reloaded.get_password(), 'login-secret')
        self.assertEqual(reloaded.get_secret(), 'enable-secret')
        self.assertNotEqual(reloaded.password_enc, 'login-secret')

    def test_admin_form_encrypts_values_on_save(self):
        form = DeviceAdminForm(data={
            'name': 'edge-2',
            'host': '192.0.2.11',
            'device_type': 'cisco_ios',
            'port': 22,
            'username': 'netadmin',
            'raw_password': 'login-secret',
            'raw_secret': 'enable-secret',
            'site_location': '',
            'is_active': True,
        })
        self.assertTrue(form.is_valid(), form.errors)
        device = form.save()
        self.assertEqual(device.get_password(), 'login-secret')
        self.assertEqual(device.get_secret(), 'enable-secret')


class ModelRegistrationTests(TestCase):
    def test_required_models_are_registered(self):
        self.assertIn(User, admin.site._registry)
        self.assertIn(Device, admin.site._registry)
        self.assertIn(CommandAuditLog, admin.site._registry)

    def test_command_log_alias_is_available(self):
        self.assertIs(CommandLog, CommandAuditLog)
