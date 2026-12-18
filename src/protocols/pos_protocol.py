"""
protocols/pos_protocol.py
=========================
Proof of Stake — Protocol Module

Stake-weighted validator selection. No mining puzzle.
Validator is chosen proportionally to stake held.
Stake follows a Pareto distribution (realistic: unequal).
Confirmation requires propagation + 2/3 honest vote.

References
----------
King & Nadal (2012) PPCoin: Peer-to-Peer Crypto-Currency with PoS.
Buterin, V. (2014) Ethereum White Paper.
Buterin et al. (2020) Combining GHOST and Casper.
Nguyen et al. (2019) Proof-of-stake mechanisms for blockchain networks.

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

import random
from src.protocols.base import ConsensusProtocol
from src.network_layer  import NetworkLayer


class PoSProtocol(ConsensusProtocol):
    """
    Proof of Stake consensus simulation.

    Stake distribution follows a Pareto distribution
    to model the real-world inequality in stake holdings
    observed on Ethereum and similar networks.
    """

    PROTOCOL_NAME = "PoS"

    def __init__(self,
                 network: NetworkLayer,
                 num_transactions: int     = 100,
                 byzantine_fraction: float = 0.10):

        super().__init__(network, num_transactions, byzantine_fraction)

        # Pareto stake distribution — realistic unequal holdings
        # Shape parameter 1.5 gives moderate inequality
        raw_stakes      = [random.paretovariate(1.5)
                           for _ in range(network.num_nodes)]
        self.stakes     = {i: raw_stakes[i] for i in range(network.num_nodes)}
        self.total_stake = sum(self.stakes.values())

    # ── Theoretical bound ────────────────────────────────────

    def fault_tolerance_pct(self) -> float:
        """
        PoS is safe when honest validators hold > 2/3 of total stake.
        Nothing-at-stake problem arises when validators hold stake
        on multiple competing chains (Nguyen et al., 2019).
        """
        return 33.3

    # ── Internal helpers ─────────────────────────────────────

    def _select_validator(self) -> int:
        """
        Weighted random selection by stake.
        Only honest nodes are eligible for selection.
        """
        honest_ids = list(range(self.honest_nodes))
        weights    = [self.stakes[i] for i in honest_ids]
        return random.choices(honest_ids, weights=weights, k=1)[0]

    # ── Core consensus round ─────────────────────────────────

    def run_consensus(self) -> dict:
        """
        Simulate one PoS consensus round.

        1. Validator selected proportionally to stake.
        2. Validator broadcasts block proposal.
        3. Honest validators vote — requires 2/3 to confirm.
        4. Confirmation time = proposal propagation + vote aggregation.
        """
        if self.honest_nodes <= 0:
            return {
                'tps'            : 0.0,
                'latency_ms'     : float('inf'),
                'resource_rounds': 1.0,
                'fault_tolerance': self.fault_tolerance_pct(),
            }

        validator  = self._select_validator()

        # Block proposal propagation to all nodes
        prop_delay_s  = self.network.broadcast_delay(validator) / 1000.0

        # Vote aggregation — one additional latency round
        vote_delay_s  = self.network.average_latency() / 1000.0

        confirm_time  = prop_delay_s + vote_delay_s

        block_size    = min(self.num_transactions, 200)
        tps           = block_size / confirm_time if confirm_time > 0 else 0.0

        # PoS has no wasted computation — one round per block
        resource_rounds = 1.0

        return {
            'tps'            : tps,
            'latency_ms'     : confirm_time * 1000,
            'resource_rounds': resource_rounds,
            'fault_tolerance': self.fault_tolerance_pct(),
        }
