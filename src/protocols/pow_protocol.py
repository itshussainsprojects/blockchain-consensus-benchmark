"""
protocols/pow_protocol.py
=========================
Proof of Work — Protocol Module

Models the hash puzzle competition where nodes race
to solve a computationally expensive puzzle.
Mining time follows an exponential distribution.
The winning node broadcasts the block to all peers.

References
----------
Nakamoto, S. (2008) Bitcoin: A Peer-to-Peer Electronic Cash System.
Gervais et al. (2016) On the security and performance of PoW blockchains.
Shi et al. (2021) Confronting the carbon-footprint challenge of blockchain.
Mighan et al. (2024) Forking-based attacks in Ethereum with PoW consensus.

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

import random
from src.protocols.base import ConsensusProtocol
from src.network_layer  import NetworkLayer


class PoWProtocol(ConsensusProtocol):
    """
    Proof of Work consensus simulation.

    Parameters
    ----------
    difficulty : mean mining time in seconds (higher = harder puzzle)
    """

    PROTOCOL_NAME = "PoW"

    def __init__(self,
                 network: NetworkLayer,
                 num_transactions: int  = 100,
                 difficulty: float      = 10.0,
                 byzantine_fraction: float = 0.10):

        super().__init__(network, num_transactions, byzantine_fraction)
        self.difficulty = difficulty

    # ── Theoretical bound ────────────────────────────────────

    def fault_tolerance_pct(self) -> float:
        """
        PoW is secure while honest nodes hold > 50% of hash power.
        A 51% attack breaks the protocol (Mighan et al., 2024).
        """
        return 50.0

    # ── Internal helpers ─────────────────────────────────────

    def _mine_time(self) -> float:
        """
        Exponentially distributed mining time (seconds).
        Mean = self.difficulty — higher difficulty = slower mining.
        """
        return random.expovariate(1.0 / self.difficulty)

    # ── Core consensus round ─────────────────────────────────

    def run_consensus(self) -> dict:
        """
        Simulate one PoW consensus round.

        1. All honest nodes start mining simultaneously.
        2. Winner = node with shortest mining time.
        3. Winner broadcasts block — all nodes receive it
           after their propagation delay.
        4. Confirmation time = mine_time + max_propagation_delay.
        """
        if self.honest_nodes <= 0:
            return {
                'tps'            : 0.0,
                'latency_ms'     : float('inf'),
                'resource_rounds': 1.0,
                'fault_tolerance': self.fault_tolerance_pct(),
            }

        # Each honest node mines independently
        honest_ids = list(range(self.honest_nodes))
        mine_times = {n: self._mine_time() for n in honest_ids}

        winner    = min(mine_times, key=mine_times.get)
        mine_t    = mine_times[winner]

        # Block propagation to all other nodes
        prop_delay_s = self.network.broadcast_delay(winner) / 1000.0

        confirm_time = mine_t + prop_delay_s

        # Throughput: Bitcoin caps blocks at ~500 transactions
        block_size = min(self.num_transactions, 500)
        tps        = block_size / confirm_time if confirm_time > 0 else 0.0

        # Resource: wasted compute = failed miners / winner
        resource_rounds = self.network.num_nodes / max(self.honest_nodes, 1)

        return {
            'tps'            : tps,
            'latency_ms'     : confirm_time * 1000,
            'resource_rounds': resource_rounds,
            'fault_tolerance': self.fault_tolerance_pct(),
        }
