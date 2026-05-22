"""
Class needed by every experiment (Rabi, T1, later sweeps)
Function implemented:
- run()   : Run the experiment on the simulated hardware
- config  : A dictionary of parameters needed (sweep ranges, thresholds, etc.).
- fit()   : Fit the raw data and return a result (e.g., a T1 value).
"""

from abc import ABC, abstractmethod
from typing import Dict, Any

from quantumleap.instruments.base import Instrument


class Experiment(ABC):
    """
    Abstract interface for quantum experiments.

    All experiments will inherit from this.
    The calibration system will interact with this interface, not Qiskit directly.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Args:
            config (dict): A dictionary of experiment parameters, coming from
            the project configuraion (set in a YAML file).
        """
        self.config = config

    @abstractmethod
    def run(self, instrument: Instrument) -> Dict[str, Any]:
        """
        Run the experiment on the simulated instrument.

        Args:
            instrument: A hardware driver (e.g., SimulatedQubit) implementing the Instrument interface.

        Returns:
            dict: A structured result that includes at least:
                  - 'fitted': the fitted T1 (or Rabi frequency, etc.)
                  - 'raw_data': the raw counts and delay times.
        """
        pass

    @abstractmethod
    def fit(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fit the raw data to a physical model.

        For T1, this will fit an exponential decay.
        For Rabi, it will fit an oscillation.

        Args:
            raw_data (dict): The output from the `run` method.

        Returns:
            dict: The fitted parameters (e.g., {"T1": 1.2e-4}).
        """
        pass