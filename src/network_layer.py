"""
network_layer.py
================
Layer 2 — Network Layer

Models a configurable peer-to-peer blockchain network
using NetworkX. Handles node topology, peer connections,
and message propagation delay.

Inspired by the reenterable model design of
Zaitsev et al. (2024), where a single component
represents all nodes rather than duplicating per node.

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

import random
import networkx as nx
import numpy as np


class NetworkLayer:
    """
    Builds a configurable P2P network topology.

    Parameters
    ----------
    num_nodes      : total nodes in the network
    min_latency_ms : minimum edge propagation delay (ms)
    max_latency_ms : maximum edge propagation delay (ms)
    """

    def __init__(self,
                 num_nodes: int,
                 min_latency_ms: float = 10.0,
                 max_latency_ms: float = 500.0):

        self.num_nodes   = num_nodes
        self.min_latency = min_latency_ms
        self.max_latency = max_latency_ms

        # Complete graph — every node connected to every other
        # Simplification noted: real Bitcoin uses gossip topology
        # (Nagayama et al., 2020). Gossip topology = future work.
        self.graph = nx.complete_graph(num_nodes)
        self._assign_latencies()

    # ── Latency assignment ───────────────────────────────────

    def _assign_latencies(self):
        """Assign uniform-random propagation delay to each edge."""
        for u, v in self.graph.edges():
            delay = random.uniform(self.min_latency, self.max_latency)
            self.graph[u][v]['latency'] = delay

    # ── Query methods ────────────────────────────────────────

    def get_latency(self, sender: int, receiver: int) -> float:
        """Propagation delay (ms) between two nodes."""
        if sender == receiver:
            return 0.0
        return self.graph[sender][receiver]['latency']

    def broadcast_delay(self, sender: int) -> float:
        """
        Maximum delay for a broadcast from sender to all nodes.
        This is the worst-case block propagation time.
        """
        delays = [
            self.get_latency(sender, r)
            for r in range(self.num_nodes)
            if r != sender
        ]
        return max(delays) if delays else 0.0

    def average_latency(self) -> float:
        """Mean latency across all edges (ms)."""
        values = [
            d['latency']
            for _, _, d in self.graph.edges(data=True)
        ]
        return float(np.mean(values)) if values else 0.0

    def __repr__(self):
        return (f"NetworkLayer(nodes={self.num_nodes}, "
                f"latency={self.min_latency}–{self.max_latency} ms)")
