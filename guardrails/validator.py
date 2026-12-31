import re


NUM = r'(0|[1-9][0-9]*)'
IFACE = rf'(GigabitEthernet|FastEthernet|Loopback|Vlan){NUM}(/{NUM})*'
IP = r'(?:[0-9]{1,3}[.]){3}[0-9]{1,3}'

READ_RULES = [
    r'show (version|ip interface brief|ip route|vlan brief|cdp neighbors|logging)',
    r'show interfaces(?: status| description)?',
    rf'show interfaces {IFACE}',
    rf'ping {IP}',
    rf'traceroute {IP}',
]

CONFIG_RULES = [
    r'no shutdown',
    r'shutdown',
    r'description [A-Za-z0-9 _.-]{1,80}',
    rf'ip address {IP} {IP}',
    r'switchport mode access',
    r'switchport access vlan ([1-9][0-9]{0,2}|[1-3][0-9]{3}|40[0-8][0-9]|409[0-4])',
    r'vlan ([1-9][0-9]{0,2}|[1-3][0-9]{3}|40[0-8][0-9]|409[0-4])',
    r'name [A-Za-z0-9_-]{1,32}',
]


def _match(rules, command):
    return any(re.fullmatch(rule, command) for rule in rules)


def _valid_ipv4(address):
    parts = address.split('.')
    return len(parts) == 4 and all(
        part.isdigit() and str(int(part)) == part and 0 <= int(part) <= 255
        for part in parts
    )


def validate(commands, protected=()):
    if not commands or not isinstance(commands, (list, tuple)) or len(commands) > 20:
        return 'blocked', 'Empty or oversized command list'
    protected = {str(item).lower() for item in protected}
    current = None
    reads = configs = 0
    for raw_command in commands:
        if not isinstance(raw_command, str) or not raw_command.isprintable():
            return 'blocked', 'Invalid characters'
        if any(ch in raw_command for ch in ';|?'):
            return 'blocked', 'Command chaining or pipes are not allowed'
        command = raw_command.strip()
        if command.startswith(('ping ', 'traceroute ')):
            address = command.split(maxsplit=1)[1]
            if not _valid_ipv4(address):
                return 'blocked', f'Invalid IP address: {address}'
        elif command.startswith('ip address '):
            addresses = command.split()[2:]
            if len(addresses) != 2 or not all(_valid_ipv4(address) for address in addresses):
                return 'blocked', 'Invalid IP address'
        if _match(READ_RULES, command):
            reads += 1
        elif re.fullmatch(rf'interface {IFACE}', command):
            current = command.split()[1].lower()
            if current in protected:
                return 'blocked', 'Protected interface'
            configs += 1
        elif _match(CONFIG_RULES, command):
            configs += 1
        else:
            return 'blocked', f'Command not in allowlist: {command}'
    if reads and configs:
        return 'blocked', 'Read and configuration commands cannot be mixed'
    return ('config', 'Approval required') if configs else ('read', 'Read only')


class CommandGuardrails:
    @classmethod
    def validate(cls, command):
        if isinstance(command, str):
            return cls._legacy_result(validate([command]))
        return cls._legacy_result(validate(command))

    @staticmethod
    def _legacy_result(result):
        risk, reason = result
        return risk == 'read', reason if risk != 'read' else 'Passed.'
