import re

from guardrails.validator import validate
from network.drivers.netmiko_driver import execute

from .base import BaseAdapter, register


@register('cisco_ios')
class CiscoIOSAdapter(BaseAdapter):
    def validate(self, commands):
        return validate(commands, self.device.protected_interfaces)

    def execute(self, commands, risk):
        return execute(self.device, commands, risk)

    def health(self):
        return execute(self.device, ['show ip interface brief'], 'read')

    def backup(self):
        return execute(self.device, ['show running-config'], 'read')


@register('huawei')
class HuaweiVRPAdapter(BaseAdapter):
    READ_RULES = (
        r'display (version|interface brief|ip interface brief|ip routing-table|vlan)',
    )
    CONFIG_RULES = (
        r'interface (?:[A-Za-z][A-Za-z0-9_.-]*)(?:/\d+)*',
        r'(?:undo )?shutdown',
        r'description [A-Za-z0-9 _.-]{1,80}',
    )

    def validate(self, commands):
        if not commands or not isinstance(commands, (list, tuple)) or len(commands) > 20:
            return 'blocked', 'Empty or oversized command list'
        has_config = False
        for command in commands:
            if not isinstance(command, str) or not command.isprintable():
                return 'blocked', 'Invalid characters'
            if any(char in command for char in ';|&'):
                return 'blocked', 'Command chaining is not allowed'
            if any(re.fullmatch(rule, command) for rule in self.READ_RULES):
                continue
            if any(re.fullmatch(rule, command) for rule in self.CONFIG_RULES):
                has_config = True
                continue
            return 'blocked', f'Command not in VRP allowlist: {command}'
        return ('config', 'Approval required') if has_config else ('read', 'Read only')

    def execute(self, commands, risk):
        return execute(self.device, commands, risk)

    def health(self):
        return execute(self.device, ['display ip interface brief'], 'read')

    def backup(self):
        return execute(self.device, ['display current-configuration'], 'read')


@register('mikrotik_routeros')
class MikroTikAdapter(BaseAdapter):
    ALLOWED_READ = (
        r'/interface print',
        r'/ip address print',
        r'/ip route print',
        r'/system resource print',
    )
    ALLOWED_CONFIG = (
        r'/interface (enable|disable) [A-Za-z0-9_.-]+',
        r'/interface set [A-Za-z0-9_.-]+ (comment="[A-Za-z0-9 _.-]{1,80}")',
    )

    def validate(self, commands):
        if not commands or not isinstance(commands, (list, tuple)) or len(commands) > 20:
            return 'blocked', 'Empty or oversized command list'
        has_config = False
        for command in commands:
            if not isinstance(command, str) or not command.isprintable():
                return 'blocked', 'Invalid characters'
            if any(char in command for char in ';|&'):
                return 'blocked', 'Command chaining is not allowed'
            if any(re.fullmatch(rule, command) for rule in self.ALLOWED_READ):
                continue
            if any(re.fullmatch(rule, command) for rule in self.ALLOWED_CONFIG):
                has_config = True
                continue
            return 'blocked', f'Command not in RouterOS allowlist: {command}'
        return ('config', 'Approval required') if has_config else ('read', 'Read only')

    def execute(self, commands, risk):
        return execute(self.device, commands, risk)

    def health(self):
        return execute(self.device, ['/interface print'], 'read')

    def backup(self):
        return execute(self.device, ['/export'], 'read')


@register('linux')
class LinuxAdapter(BaseAdapter):
    READ_COMMANDS = {
        'uptime',
        'df -h',
        'free -h',
        'ps -eo pid,comm,%cpu,%mem',
        'systemctl is-active ssh',
        'systemctl is-active nginx',
        'systemctl is-active docker',
    }
    ALLOWED_SERVICES = {'ssh', 'nginx', 'docker'}

    def validate(self, commands):
        if not commands or not isinstance(commands, (list, tuple)) or len(commands) > 20:
            return 'blocked', 'Empty or oversized command list'
        has_config = False
        for command in commands:
            if command in self.READ_COMMANDS:
                continue
            match = re.fullmatch(r'systemctl (?:start|stop|restart) ([a-zA-Z0-9_-]+)', command)
            if match and match.group(1) in self.ALLOWED_SERVICES:
                has_config = True
                continue
            return 'blocked', f'Command not in Linux allowlist: {command}'
        return ('config', 'Approval required') if has_config else ('read', 'Read only')

    def execute(self, commands, risk):
        return execute(self.device, commands, risk)

    def health(self):
        return execute(self.device, ['uptime', 'df -h', 'free -h'], 'read')

    def backup(self):
        return execute(self.device, ['uname -a', 'cat /etc/os-release'], 'read')
