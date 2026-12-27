import time
from netmiko import ConnectHandler

class NetmikoExecutionDriver:
    @staticmethod
    def execute_command(device, command, timeout=15):
        start = time.time()
        params = {'device_type': device.vendor, 'host': device.ip_address, 'username': device.username, 'password': device.get_password(), 'port': device.port, 'timeout': timeout}
        if device.get_secret():
            params['secret'] = device.get_secret()
        try:
            with ConnectHandler(**params) as conn:
                if params.get('secret'):
                    conn.enable()
                out = conn.send_command(command, read_timeout=timeout)
                return {'success': True, 'output': out, 'error': None, 'execution_time_ms': int((time.time()-start)*1000)}
        except Exception as e:
            return {'success': False, 'output': '', 'error': str(e), 'execution_time_ms': int((time.time()-start)*1000)}
