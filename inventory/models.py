import os
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ImproperlyConfigured


def get_cipher():
    key = os.environ.get('FIELD_KEY') or os.environ.get('DEVICE_ENCRYPTION_KEY')
    if not key:
        raise ImproperlyConfigured('FIELD_KEY is not configured')
    return Fernet(key.encode() if isinstance(key, str) else key)


_fernet = get_cipher


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin'
        ENGINEER = 'engineer'
        VIEWER = 'viewer'
        ENDUSER = 'enduser'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VIEWER)

    @property
    def can_operate(self):
        return self.role in (self.Role.ADMIN, self.Role.ENGINEER)


class Device(models.Model):
    VENDOR_CHOICES = [
        ('cisco_ios', 'Cisco IOS'),
        ('huawei', 'Huawei VRP'),
        ('mikrotik_routeros', 'MikroTik'),
        ('linux', 'Linux'),
        ('docker', 'Docker'),
        ('aws', 'Amazon Web Services'),
    ]
    name = models.CharField(max_length=100, unique=True)
    host = models.GenericIPAddressField(unique=True)
    device_type = models.CharField(max_length=30, choices=VENDOR_CHOICES, default='cisco_ios')
    username = models.CharField(max_length=100)
    password_enc = models.TextField()
    secret_enc = models.TextField(blank=True)
    protected_interfaces = models.JSONField(default=list, blank=True)
    port = models.PositiveIntegerField(default=22)
    site_location = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def set_password(self, raw):
        self.password_enc = get_cipher().encrypt(raw.encode()).decode()

    def get_password(self):
        return get_cipher().decrypt(self.password_enc.encode()).decode()

    def set_secret(self, raw):
        self.secret_enc = get_cipher().encrypt(raw.encode()).decode() if raw else ''

    def get_secret(self):
        return get_cipher().decrypt(self.secret_enc.encode()).decode() if self.secret_enc else ''

    @property
    def hostname(self):
        return self.name

    @hostname.setter
    def hostname(self, value):
        self.name = value

    @property
    def ip_address(self):
        return self.host

    @ip_address.setter
    def ip_address(self, value):
        self.host = value

    @property
    def vendor(self):
        return self.device_type

    @vendor.setter
    def vendor(self, value):
        self.device_type = value

    def __str__(self):
        return f'{self.name} ({self.host})'

    def __init__(self, *args, **kwargs):
        if 'hostname' in kwargs:
            kwargs['name'] = kwargs.pop('hostname')
        if 'ip_address' in kwargs:
            kwargs['host'] = kwargs.pop('ip_address')
        if 'vendor' in kwargs:
            kwargs['device_type'] = kwargs.pop('vendor')
        super().__init__(*args, **kwargs)


class CommandLog(models.Model):
    RISK_CHOICES = [('read', 'Read'), ('config', 'Configuration'), ('blocked', 'Blocked')]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('blocked', 'Blocked'),
        ('rejected', 'Rejected'),
        ('PENDING_APPROVAL', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                             related_name='requests')
    device = models.ForeignKey(Device, on_delete=models.PROTECT, related_name='audit_logs')
    prompt = models.TextField()
    commands = models.JSONField(default=list)
    risk = models.CharField(max_length=10, choices=RISK_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    output = models.TextField(blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
        related_name='approvals')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['device', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        command = ', '.join(self.commands) if isinstance(self.commands, list) else str(self.commands)
        return f'[{self.status}] {self.device.name}: {command}'

    def __init__(self, *args, **kwargs):
        if 'natural_language_prompt' in kwargs:
            kwargs['prompt'] = kwargs.pop('natural_language_prompt')
        if 'generated_command' in kwargs:
            kwargs['commands'] = [kwargs.pop('generated_command')]
        if 'raw_output' in kwargs:
            kwargs['output'] = kwargs.pop('raw_output')
        super().__init__(*args, **kwargs)

    @property
    def natural_language_prompt(self):
        return self.prompt

    @natural_language_prompt.setter
    def natural_language_prompt(self, value):
        self.prompt = value

    @property
    def generated_command(self):
        return self.commands[0] if isinstance(self.commands, list) and self.commands else ''

    @generated_command.setter
    def generated_command(self, value):
        self.commands = [value]

    @property
    def raw_output(self):
        return self.output

    @raw_output.setter
    def raw_output(self, value):
        self.output = value

    @property
    def ai_explanation(self):
        return ''

    @property
    def timestamp(self):
        return self.created_at

    @property
    def execution_time_ms(self):
        return 0


CommandAuditLog = CommandLog
