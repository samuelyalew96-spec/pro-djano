from abc import ABC, abstractmethod


REGISTRY = {}


def register(device_type):
    def wrapper(cls):
        if device_type in REGISTRY:
            raise ValueError(f'Adapter already registered: {device_type}')
        REGISTRY[device_type] = cls
        return cls
    return wrapper


class BaseAdapter(ABC):
    def __init__(self, device):
        self.device = device

    @abstractmethod
    def validate(self, commands):
        """Return (risk, reason) under this platform's own policy."""

    @abstractmethod
    def execute(self, commands, risk):
        pass

    @abstractmethod
    def health(self):
        pass

    @abstractmethod
    def backup(self):
        pass


def get_adapter(device):
    try:
        return REGISTRY[device.device_type](device)
    except KeyError as exc:
        raise ValueError(f'No adapter for this device type: {device.device_type}') from exc
