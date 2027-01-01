import hashlib

from django.db import models

from inventory.models import Device, get_cipher


class MonitorPolicy(models.Model):
    device = models.OneToOneField(Device, on_delete=models.CASCADE, related_name='monitor_policy')
    interfaces = models.JSONField(default=list, blank=True)
    auto_enable = models.BooleanField(default=False)

    def __str__(self):
        return f'Monitor policy: {self.device.name}'


class Alert(models.Model):
    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]

    device = models.ForeignKey(Device, on_delete=models.PROTECT, related_name='alerts')
    key = models.CharField(max_length=100, default='general')
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='critical')
    message = models.TextField()
    heal_attempted = models.BooleanField(default=False)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['resolved', 'severity', 'created_at']),
        ]

    def __str__(self):
        return f'{self.severity}: {self.device.name} - {self.message}'


class ConfigBackup(models.Model):
    device = models.ForeignKey(Device, on_delete=models.PROTECT, related_name='config_backups')
    content_enc = models.TextField()
    sha256 = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['device', 'created_at'])]

    def get_content(self):
        return get_cipher().decrypt(self.content_enc.encode()).decode()

    @classmethod
    def digest(cls, content):
        return hashlib.sha256(content.encode()).hexdigest()

    def __str__(self):
        return f'Backup {self.device.name} {self.created_at}'


Backup = ConfigBackup
