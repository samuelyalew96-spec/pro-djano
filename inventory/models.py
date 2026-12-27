import os
from django.db import models
from django.contrib.auth.models import User
from cryptography.fernet import Fernet

def get_cipher():
    key = os.environ.get('DEVICE_ENCRYPTION_KEY')
    if not key:
        key = Fernet.generate_key().decode()
        os.environ['DEVICE_ENCRYPTION_KEY'] = key
    return Fernet(key.encode() if isinstance(key, str) else key)

class Device(models.Model):
    VENDOR_CHOICES = [('cisco_ios','Cisco IOS'),('huawei','Huawei VRP'),('mikrotik_routeros','MikroTik'),('linux','Linux')]
    hostname = models.CharField(max_length=100, unique=True)
    ip_address = models.GenericIPAddressField(unique=True)
    vendor = models.CharField(max_length=30, choices=VENDOR_CHOICES, default='cisco_ios')
    port = models.PositiveIntegerField(default=22)
    username = models.CharField(max_length=100)
    encrypted_password = models.BinaryField()
    encrypted_secret = models.BinaryField(null=True, blank=True)
    site_location = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def set_password(self, raw):
        self.encrypted_password = get_cipher().encrypt(raw.encode())

    def get_password(self):
        return get_cipher().decrypt(bytes(self.encrypted_password)).decode()

    def set_secret(self, raw):
        if raw:
            self.encrypted_secret = get_cipher().encrypt(raw.encode())

    def get_secret(self):
        return get_cipher().decrypt(bytes(self.encrypted_secret)).decode() if self.encrypted_secret else ''

    def __str__(self):
        return f'{self.hostname} ({self.ip_address})'

class CommandAuditLog(models.Model):
    STATUS_CHOICES = [('SUCCESS','Success'),('BLOCKED','Blocked by Guardrails'),('FAILED','Execution Failed')]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='audit_logs')
    natural_language_prompt = models.TextField()
    generated_command = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    raw_output = models.TextField(blank=True)
    ai_explanation = models.TextField(blank=True)
    execution_time_ms = models.PositiveIntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f'[{self.status}] {self.device.hostname}: {self.generated_command}'
