"""Radio-independent transport interface.

This contract is a future adapter boundary. The active SOS simulated queue in
backend/app.py remains the current implementation and is not yet wired through
this module. Physical E22/RA-08H adapters must not be advertised until tested.
"""
from abc import ABC, abstractmethod
from enum import Enum


class TransportStatus(str, Enum):
    SIMULATED = "SIMULATED"
    NOT_CONFIGURED = "NOT_CONFIGURED"
    INITIALIZING = "INITIALIZING"
    CONNECTED = "CONNECTED"
    DEGRADED = "DEGRADED"
    DISCONNECTED = "DISCONNECTED"
    ERROR = "ERROR"


class TransportAdapter(ABC):
    @abstractmethod
    def initialize(self, config=None):
        raise NotImplementedError

    @abstractmethod
    def connect(self):
        raise NotImplementedError

    @abstractmethod
    def send(self, message):
        raise NotImplementedError

    @abstractmethod
    def receive(self):
        raise NotImplementedError

    @abstractmethod
    def get_status(self):
        raise NotImplementedError

    @abstractmethod
    def close(self):
        raise NotImplementedError
