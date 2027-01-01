import hashlib

from celery import shared_task

from guardrails.validator import validate
from inventory.models import Device
from network.drivers.netmiko_driver import DeviceError, execute

from .models import Alert, ConfigBackup, MonitorPolicy
from .notify import send_telegram


VOLATILE = (
    '! Last configuration change',
    '! NVRAM config last updated',
    'Current configuration :',
    'Building configuration',
    'ntp clock-period',
)


def raise_alert(device, key, message, severity='critical'):
    alert, created = Alert.objects.get_or_create(
        device=device,
        key=key,
        resolved=False,
        defaults={'severity': severity, 'message': message},
    )
    if created:
        send_telegram(f'{device.name}: {message}')
    return alert


def clear_alert(device, key):
    Alert.objects.filter(device=device, key=key, resolved=False).update(resolved=True)


def backup(device):
    text = execute(device, ['show running-config'], 'read')
    stable = '\n'.join(
        line for line in text.splitlines()
        if not line.startswith(VOLATILE)
    )
    digest = hashlib.sha256(stable.encode()).hexdigest()
    last = ConfigBackup.objects.filter(device=device).order_by('-created_at').first()
    if last and last.sha256 == digest:
        return last
    from inventory.models import get_cipher
    return ConfigBackup.objects.create(
        device=device,
        sha256=digest,
        content_enc=get_cipher().encrypt(text.encode()).decode(),
    )


def heal(device, interface_name, alert):
    commands = [f'interface {interface_name}', 'no shutdown']
    risk, _ = validate(commands, device.protected_interfaces)
    if alert.heal_attempted or risk != 'config':
        return False
    alert.heal_attempted = True
    alert.save(update_fields=['heal_attempted'])
    backup(device)
    execute(device, commands, 'config')
    send_telegram(f'{device.name}: automatic enable attempted on {interface_name}')
    return True


def restore(device, backup):
    if backup.sha256 != backup.digest(backup.get_content()):
        raise ValueError('Backup integrity check failed')
    content = backup.get_content()
    lines = [line for line in content.splitlines() if line.strip()]
    return execute(device, lines, 'config')


@shared_task
def health_check():
    policies = MonitorPolicy.objects.select_related('device').filter(device__is_active=True)
    for policy in policies:
        device = policy.device
        try:
            output = execute(device, ['show ip interface brief'], 'read')
            clear_alert(device, 'reach')
            rows = {}
            for line in output.splitlines():
                parts = line.split()
                if parts:
                    rows[parts[0]] = line
            for name in policy.interfaces:
                line = rows.get(name, '')
                fields = line.split()
                if len(fields) >= 2 and fields[-2:] == ['up', 'up']:
                    clear_alert(device, name)
                    continue
                alert = raise_alert(device, name, f'{name} is not up')
                if policy.auto_enable and 'administratively down' in line:
                    heal(device, name, alert)
        except DeviceError as exc:
            raise_alert(device, 'reach', str(exc))


@shared_task
def backup_all():
    for device in Device.objects.filter(is_active=True):
        try:
            backup(device)
            clear_alert(device, 'backup')
        except DeviceError as exc:
            raise_alert(device, 'backup', str(exc))
