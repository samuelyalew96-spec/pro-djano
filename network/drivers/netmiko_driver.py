import logging
import time
from netmiko import (
    ConnectHandler,
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)


logger = logging.getLogger(__name__)


class DeviceError(Exception):
    pass


def _connect(device, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            return ConnectHandler(
                device_type=device.device_type,
                host=device.host,
                username=device.username,
                password=device.get_password(),
                secret=device.get_secret(),
                port=getattr(device, 'port', 22),
                conn_timeout=10,
            )
        except NetmikoAuthenticationException:
            raise DeviceError('Authentication failed')
        except NetmikoTimeoutException:
            logger.warning('Timeout for %s, attempt %s', device.name, attempt)
            if attempt < attempts:
                time.sleep(2 ** attempt)
        except Exception:
            logger.exception('SSH error for %s', device.name)
            raise DeviceError('SSH connection failed; check host key and settings')
    raise DeviceError('Device unreachable')


def execute(device, commands, risk):
    if risk not in ('read', 'config'):
        raise DeviceError('Refusing to execute a blocked request')
    conn = _connect(device)
    try:
        if device.get_secret():
            conn.enable()
        if risk == 'read':
            return '\n'.join(
                conn.send_command(command, read_timeout=30)
                for command in commands
            )
        return conn.send_config_set(
            commands,
            error_pattern='% (Invalid|Incomplete|Ambiguous)',
        )
    except Exception:
        logger.exception('Execution error on %s', device.name)
        raise DeviceError('Execution failed; verify the device state manually')
    finally:
        conn.disconnect()


class NetmikoExecutionDriver:
    @staticmethod
    def execute_command(device, command, timeout=15):
        start = time.time()
        try:
            output = execute(device, [command], 'read')
            return {
                'success': True,
                'output': output,
                'error': None,
                'execution_time_ms': int((time.time() - start) * 1000),
            }
        except DeviceError as exc:
            return {
                'success': False,
                'output': '',
                'error': str(exc),
                'execution_time_ms': int((time.time() - start) * 1000),
            }
