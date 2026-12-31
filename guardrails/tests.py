from django.test import TestCase
from django.test import SimpleTestCase
from guardrails.validator import validate
from ai_engine.agent import redact


class ValidatorTests(SimpleTestCase):
    def test_read(self):
        self.assertEqual(validate(['show version'])[0], 'read')

    def test_destructive_command_blocked(self):
        self.assertEqual(validate(['reload'])[0], 'blocked')

    def test_protected_interface_blocked(self):
        commands = ['interface GigabitEthernet0/0', 'shutdown']
        self.assertEqual(
            validate(commands, ['GigabitEthernet0/0'])[0],
            'blocked',
        )

    def test_prompt_injection_blocked(self):
        self.assertEqual(validate(['erase startup-config'])[0], 'blocked')

    def test_20_commands_accepted_and_21_blocked(self):
        commands = ['show version'] * 20
        self.assertEqual(validate(commands)[0], 'read')
        self.assertEqual(validate(commands + ['show version'])[0], 'blocked')

    def test_vlan_boundaries(self):
        self.assertEqual(validate(['vlan 4094'])[0], 'config')
        self.assertEqual(validate(['vlan 4095'])[0], 'blocked')

    def test_leading_zero_interface_blocked(self):
        self.assertEqual(
            validate(['interface GigabitEthernet00/0'])[0],
            'blocked',
        )

    def test_pipe_and_newline_blocked(self):
        self.assertEqual(validate(['show version | include up'])[0], 'blocked')
        self.assertEqual(validate(['show version\nreload'])[0], 'blocked')

    def test_read_and_config_mixed_blocked(self):
        self.assertEqual(
            validate(['show version', 'interface GigabitEthernet0/1', 'shutdown'])[0],
            'blocked',
        )

    def test_invalid_ipv4_addresses_blocked(self):
        self.assertEqual(validate(['ping 999.1.1.1'])[0], 'blocked')
        self.assertEqual(
            validate(['interface GigabitEthernet0/1', 'ip address 1.2.3.999 255.255.255.0'])[0],
            'blocked',
        )


class RedactionTests(SimpleTestCase):
    def test_password_and_secret_are_redacted(self):
        redacted = redact('password hunter2 and secret enable123')
        self.assertNotIn('hunter2', redacted)
        self.assertNotIn('enable123', redacted)
