"""
protocols/pbft_protocol.py
==========================
Practical Byzantine Fault Tolerance — Protocol Module

Three-phase commit protocol designed for permissioned networks.
Phases: PRE-PREPARE → PREPARE → COMMIT
Consensus requires 2f+1 matching messages (f = Byzantine nodes).
Communication complexity is O(n²) — limits scaling beyond ~100 nodes.

References
----------
Castro & Liskov (1999) Practical Byzantine Fault Tolerance. OSDI.
Lamport, Shostak & Pease (1982) The Byzantine Generals Problem.
Wu & Jiang (2022) SEGBFT: A scalable consensus protocol.

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

from src.protocols.base import ConsensusProtocol
from src.network_layer  import NetworkLayer


class PBFTProtocol(ConsensusProtocol):
    """
    Practical Byzantine Fault Tolerance consensus simulation.

    The three-phase message exchange is modelled as three
    sequential all-to-all broadcast rounds. Each round
    incurs the average network latency of one message hop.

    The O(n²) communication overhead is captured in the
    resource_rounds metric and is visible in results as
    node count increases.
    """

    PROTOCOL_NAME = "PBFT"

    def __init__(self,
                 network: NetworkLayer,
                 num_transactions: int     = 100,
                 byzantine_fraction: float = 0.10):

        super().__init__(network, num_transactions, byzantine_fraction)
        self.f = self.byzantine_nodes   # shorthand for faulty node count

    # ── Theoretical bound ────────────────────────────────────

    def fault_tolerance_pct(self) -> float:
        """
        PBFT requires f < n/3 to guarantee safety and liveness.
        Proven by Castro & Liskov (1999).
        Original theorem traces to Lamport, Shostak & Pease (1982).
        """
        return 33.3

    # ── Safety check ─────────────────────────────────────────

    def _is_safe(self) -> bool:
        """
        Returns True when Byzantine node count is within the
        provably safe threshold of one-third of total nodes.
        """
        return self.f < (self.network.num_nodes / 3.0)

    # ── Core consensus round ─────────────────────────────────

    def run_consensus(self) -> dict:
        """
        Simulate one PBFT consensus round.

        Phase 1 PRE-PREPARE : leader broadcasts block proposal
        Phase 2 PREPARE     : all nodes broadcast prepare message
        Phase 3 COMMIT      : all nodes broadcast commit message

        Each phase requires one average-latency round.
        Total latency = 3 × average_network_latency.

        If Byzantine nodes exceed n/3, consensus cannot be
        guaranteed — the protocol returns zero TPS.
        """
        # Safety check — fail fast if Byzantine threshold exceeded
        if not self._is_safe():
            return {
                'tps'            : 0.0,
                'latency_ms'     : float('inf'),
                'resource_rounds': 3.0,
                'fault_tolerance': self.fault_tolerance_pct(),
            }

        avg_lat_s    = self.network.average_latency() / 1000.0

        # Three sequential broadcast phases
        confirm_time = 3.0 * avg_lat_s

        # O(n²) message complexity — each node sends to all others
        # in each of the 3 phases
        n               = self.network.num_nodes
        resource_rounds = float(3 * n)   # 3 phases × n messages per node

        block_size = min(self.num_transactions, 1000)
        tps        = block_size / confirm_time if confirm_time > 0 else 0.0

        return {
            'tps'            : tps,
            'latency_ms'     : confirm_time * 1000,
            'resource_rounds': resource_rounds,
            'fault_tolerance': self.fault_tolerance_pct(),
        }
