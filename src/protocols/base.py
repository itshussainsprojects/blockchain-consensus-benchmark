"""
protocols/base.py
=================
Layer 1 — Protocol Layer (Abstract Base Class)

Every consensus protocol module inherits from
ConsensusProtocol and must implement:
  - run_consensus()  → returns a dict of raw KPI values
  - fault_tolerance_pct() → returns float

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

from src.network_layer import NetworkLayer


class ConsensusProtocol:
    """
    Abstract base class for all four consensus protocol modules.

    Each subclass models one protocol family and overrides
    run_consensus() with its own consensus logic.
    The shared interface ensures all protocols produce
    identical KPI outputs, making cross-protocol comparison
    fair and direct.
    """

    PROTOCOL_NAME = "Base"

    def __init__(self,
                 network: NetworkLayer,
                 num_transactions: int = 100,
                 byzantine_fraction: float = 0.0):

        self.network          = network
        self.num_transactions = num_transactions

        # Byzantine node count derived from fraction
        self.byzantine_nodes = int(network.num_nodes * byzantine_fraction)
        self.honest_nodes    = network.num_nodes - self.byzantine_nodes

    def run_consensus(self) -> dict:
        """
        Execute one consensus round and return KPI measurements.

        Returns
        -------
        dict with keys:
            tps              : float  — transactions per second
            latency_ms       : float  — confirmation latency in ms
            resource_rounds  : float  — computation cost
            fault_tolerance  : float  — max Byzantine % survived
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement run_consensus()"
        )

    def fault_tolerance_pct(self) -> float:
        """
        Return the theoretical maximum Byzantine fraction (%)
        this protocol can tolerate.
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement fault_tolerance_pct()"
        )

    def __repr__(self):
        return (f"{self.PROTOCOL_NAME}("
                f"nodes={self.network.num_nodes}, "
                f"byzantine={self.byzantine_nodes})")
