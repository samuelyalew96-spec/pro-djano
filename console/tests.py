import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from inventory.models import Device, CommandLog


User = get_user_model()


class ConsoleIntegrationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='operator',
            password='test-password',
            role=User.Role.ENGINEER,
        )
        self.device = Device(
            name='core-1',
            host='198.51.100.10',
            device_type='cisco_ios',
            username='netadmin',
        )
        self.device.set_password('login-secret')
        self.device.save()

    def test_login_required_for_console_and_api(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
        response = self.client.post('/devices/1/ask/', {'prompt': 'show version'})
        self.assertEqual(response.status_code, 302)

    def test_console_dashboard_renders(self):
        self.client.login(username='operator', password='test-password')
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'NetMind AI Console')
        self.assertContains(response, 'Audit Logs')

    def test_malformed_json_returns_400(self):
        self.client.login(username='operator', password='test-password')
        response = self.client.post(
            '/devices/{}/ask/'.format(self.device.id),
            data='{not-json',
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Request body must be valid JSON.')

    @patch('console.views.execute')
    @patch('console.views.propose')
    def test_read_query_runs_and_is_logged(self, propose_mock, execute_mock):
        self.client.login(username='operator', password='test-password')
        propose_mock.return_value = (['show ip interface brief'], 'status')
        execute_mock.return_value = 'GigabitEthernet0/1 up'
        response = self.client.post(
            '/devices/{}/ask/'.format(self.device.id),
            data=json.dumps({'prompt': 'show interfaces'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        log = CommandLog.objects.get()
        self.assertEqual(log.status, 'success')
        self.assertEqual(log.risk, 'read')
        self.assertEqual(log.user, self.user)

    @patch('console.views.propose')
    def test_config_query_is_pending(self, propose_mock):
        self.client.login(username='operator', password='test-password')
        propose_mock.return_value = (
            ['interface GigabitEthernet0/1', 'no shutdown'],
            'Enable interface',
        )
        response = self.client.post(
            '/devices/{}/ask/'.format(self.device.id),
            {'prompt': 'enable interface GigabitEthernet0/1'},
        )
        self.assertEqual(response.status_code, 200)
        log = CommandLog.objects.get()
        self.assertEqual(log.status, 'pending')
        self.assertEqual(log.risk, 'config')
        dashboard = self.client.get('/')
        self.assertContains(dashboard, 'Approve')
        self.assertContains(dashboard, 'Reject')

    @patch('console.views.propose')
    def test_blocked_query_is_logged(self, propose_mock):
        self.client.login(username='operator', password='test-password')
        propose_mock.return_value = (['reload'], 'reload')
        response = self.client.post(
            '/devices/{}/ask/'.format(self.device.id),
            {'prompt': 'reload device'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'blocked')
        self.assertEqual(CommandLog.objects.get().status, 'blocked')

    @patch('console.views.execute')
    def test_approve_executes_once_and_rejects_second_claim(self, execute_mock):
        self.client.login(username='operator', password='test-password')
        execute_mock.return_value = 'Interface changed'
        log = CommandLog.objects.create(
            user=self.user,
            device=self.device,
            prompt='enable interface',
            commands=['interface GigabitEthernet0/1', 'no shutdown'],
            risk='config',
            status='pending',
        )
        first = self.client.post('/logs/{}/approve/'.format(log.id))
        second = self.client.post('/logs/{}/approve/'.format(log.id))
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 409)
        execute_mock.assert_called_once()

    def test_viewer_cannot_use_console(self):
        viewer = User.objects.create_user(
            username='viewer',
            password='test-password',
            role=User.Role.VIEWER,
        )
        self.client.login(username='viewer', password='test-password')
        response = self.client.post(
            '/devices/{}/ask/'.format(self.device.id),
            {'prompt': 'show version'},
        )
        self.assertEqual(response.status_code, 403)

    def test_reject_is_atomic_and_records_reason(self):
        self.client.login(username='operator', password='test-password')
        log = CommandLog.objects.create(
            user=self.user,
            device=self.device,
            prompt='enable interface',
            commands=['interface GigabitEthernet0/1', 'no shutdown'],
            risk='config',
            status='pending',
        )
        first = self.client.post(
            '/logs/{}/reject/'.format(log.id),
            {'reason': 'Change not needed'},
        )
        second = self.client.post(
            '/logs/{}/reject/'.format(log.id),
            {'reason': 'Duplicate rejection'},
        )
        log.refresh_from_db()
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(log.status, 'rejected')
        self.assertEqual(log.output, 'Change not needed')
        self.assertIsNone(log.approved_by)
