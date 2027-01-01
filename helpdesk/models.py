from django.conf import settings
from django.db import models

from inventory.models import Device


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('diagnosing', 'Diagnosing'),
        ('resolved', 'Resolved'),
        ('escalated', 'Escalated'),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='tickets',
    )
    device = models.ForeignKey(
        Device,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='tickets',
    )
    description = models.TextField()
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='open')
    diagnosis = models.TextField(blank=True)
    evidence = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reporter', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f'Ticket #{self.pk}: {self.status}'
