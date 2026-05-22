"""
Virtual sample instrument for the oscillators, calibrations,

"""

from abc import ABC, abstractmethod
from typing import Any, Dict

class Instrument(ABC):
    """
    An abstract base class for all quantum hardware instruments.
    Any real instrument driver (VISA, RS232, etc.) will inherit from this.

    Functions within the class:
    - connect()    : Opens the physical connection to the hardware.
    - disconnect() : Closes the hardware connection.
    - send_pulse() : Sends a simulated pulse (e.g., a microwave pulse to a qubit).
    - read_state() : Sends a pulse to measure and return the result (0 or 1).
    - calibrate()  : Sends a pulse to adjust the value
    """

    @abstractmethod
    def connect(self) -> None:
        pass

    @abstractmethod
    def disconnect(self) -> None:
        pass

    @abstractmethod
    def send_pulse(self, amplitude: float, duration: float) -> None:
        """
        Apply an excitation pulse to the instrument.

        Args:
            amplitude: Pulse amplitude.
            duration: Pulse duration in seconds.
        """
        pass

    @abstractmethod
    def read_state(self, delay: float, shots: int) -> Dict[str, Any]:
        """
        Measure the state after waiting for a specified delay.

        Args:
            delay: Relaxation delay after excitation, in seconds.
            shots: Number of repeated measurements.

        Returns:
            Measurement data.
        """
        pass

    @abstractmethod
    def calibrate(self) -> Dict[str, Any]:
        pass