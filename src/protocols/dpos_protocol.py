"""
protocols/dpos_protocol.py
==========================
Delegated Proof of Stake — Protocol Module

Token holders elect a fixed set of delegates.
Delegates produce blocks in round-robin order on a schedule.
Block time is fixed and deterministic — no puzzle, no racing.
Achieves high throughput at the cost of some decentralisation.

References
----------
Larimer, D. (2014) Delegated Proof-of-Stake (DPoS). BitShares.
Mingxiao et al. (2017) A review on consensus algorithm of blockchain.

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

from src.protocols.base import ConsensusProtocol
from src.network_layer  import NetworkLayer


class DPoSProtocol(ConsensusProtocol):
    """
    Delegated Proof of Stake consensus simulation.

    Parameters
    ----------
    num_delegates : size of the elected delegate set (default 21,
                    matching the EOS network configuration)
    block_time_s  : fixed block production interval in seconds
    """

    PROTOCOL_NAME = "DPoS"

    def __init__(self,
                 network: NetworkLayer,
                 num_transactions: int     = 100,
                 num_delegates: int        = 21,
                 block_time_s: float       = 3.0,
                 byzantine_fraction: float = 0.10):

        super().__init__(network, num_transactions, byzantine_fraction)

        # Delegates are a fixed subset of honest nodes
        self.num_delegates = min(num_delegates, self.honest_nodes)
        self.delegates     = list(range(self.num_delegates))
        self.block_time    = block_time_s
        self._round_index  = 0   # tracks round-robin position

    # ── Theoretical bound ────────────────────────────────────

    def fault_tolerance_pct(self) -> float:
        """
        DPoS tolerates up to 1/3 of delegates behaving maliciously.
        Vote manipulation by a large delegate bloc can disrupt
        block production (Mingxiao et al., 2017).
        """
        return 33.3

    # ── Internal helpers ─────────────────────────────────────

    def _current_producer(self) -> int:
        """
        Return the current block producer in round-robin order.
        Advances the round index for the next call.
        """
        producer = self.delegates[self._round_index % self.num_delegates]
        self._round_index += 1
        return producer

    # ── Core consensus round ─────────────────────────────────

    def run_consensus(self) -> dict:
        """
        Simulate one DPoS consensus round.

        1. Current delegate produces the block on schedule.
        2. Block is broadcast to all nodes.
        3. Confirmation time = fixed block_time + propagation delay.

        DPoS throughput is high because block time is fixed
        and delegates are always ready. The trade-off is that
        the validator set is small and known, reducing decentralisation.
        """
        if self.num_delegates <= 0:
            return {
                'tps'            : 0.0,
                'latency_ms'     : float('inf'),
                'resource_rounds': 1.0,
                'fault_tolerance': self.fault_tolerance_pct(),
            }

        producer     = self._current_producer()
        prop_delay_s = self.network.broadcast_delay(producer) / 1000.0

        # Block time dominates — propagation is quick by comparison
        confirm_time = self.block_time + prop_delay_s

        # DPoS supports high block sizes — EOS handles 1000+ tx/block
        block_size   = min(self.num_transactions, 1000)
        tps          = block_size / confirm_time if confirm_time > 0 else 0.0

        # Deterministic schedule — no wasted rounds
        resource_rounds = 1.0

        return {
            'tps'            : tps,
            'latency_ms'     : confirm_time * 1000,
            'resource_rounds': resource_rounds,
            'fault_tolerance': self.fault_tolerance_pct(),
        }
