from django.test import TestCase
from guardrails.validator import CommandGuardrails
class CommandGuardrailsTests(TestCase):
    def test_valid_readonly(self):
        for c in ['show ip interface brief', 'display ip routing-table', 'ping 8.8.8.8']:
            self.assertTrue(CommandGuardrails.validate(c)[0])
    def test_blocked_commands(self):
        for c in ['reload', 'conf t', 'write erase', 'show version; reload']:
            self.assertFalse(CommandGuardrails.validate(c)[0])
