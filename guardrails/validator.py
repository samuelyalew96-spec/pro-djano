import re

class CommandGuardrails:
    ALLOWED_PREFIXES = ('show ', 'display ', 'ping ', 'traceroute ')
    FORBIDDEN = [
        'reload', 'reboot', 'shutdown', 'erase', 'delete', 'format',
        'write', 'copy', 'configure', 'conf t', 'system-view',
        'no ', 'clear ', 'debug', 'crypto', 'username',
        'enable secret', 'ip route', 'router '
    ]
    DANGEROUS = [';', '&&', '||', '`', '$(', '>', '<', '\n', '\r']

    @classmethod
    def validate(cls, cmd):
        if not cmd or not isinstance(cmd, str):
            return False, 'Invalid command.'
        c = cmd.strip()
        l = c.lower()
        for ch in cls.DANGEROUS:
            if ch in c:
                return False, f'Blocked dangerous char: {ch}'
        if not l.startswith(cls.ALLOWED_PREFIXES):
            return False, 'Only read-only commands allowed.'
        for f in cls.FORBIDDEN:
            if re.search(r'(^|\s)' + re.escape(f.strip()) + r'($|\s)', l):
                return False, f'Forbidden keyword: {f.strip()}'
        return True, 'Passed.'
