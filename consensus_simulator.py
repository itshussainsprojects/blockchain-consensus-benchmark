"""
consensus_simulator.py
======================
Main Experiment Runner

Runs all four consensus protocols through four
experiment categories and saves results to CSV.

Run this file first, then run generate_charts.py.

Usage
-----
    python consensus_simulator.py

Output
------
    results/exp1_scalability.csv
    results/exp2_load.csv
    results/exp3_network.csv
    results/exp4_adversarial.csv

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997 Independent Studies
"""

import random
import numpy as np

from src.network_layer       import NetworkLayer
from src.measurement_layer   import MeasurementLayer
from src.protocols           import (PoWProtocol, PoSProtocol,
                                     DPoSProtocol, PBFTProtocol)

# ── Reproducibility ──────────────────────────────────────────
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# ── Protocol registry ────────────────────────────────────────
PROTOCOLS = {
    'PoW' : PoWProtocol,
    'PoS' : PoSProtocol,
    'DPoS': DPoSProtocol,
    'PBFT': PBFTProtocol,
}


# ════════════════════════════════════════════════════════════
# EXPERIMENT RUNNER
# ════════════════════════════════════════════════════════════

def run_experiment(protocol_name: str,
                   node_counts:   list,
                   tx_load:       int   = 100,
                   min_latency:   float = 10.0,
                   max_latency:   float = 200.0,
                   byz_fraction:  float = 0.10,
                   num_trials:    int   = 5,
                   extra_fields:  dict  = None) -> list:
    """
    Run one protocol across a list of node counts.
    Repeat each configuration num_trials times and average.

    Parameters
    ----------
    protocol_name : 'PoW', 'PoS', 'DPoS', or 'PBFT'
    node_counts   : list of node counts to test
    tx_load       : transactions per block
    min_latency   : minimum edge latency (ms)
    max_latency   : maximum edge latency (ms)
    byz_fraction  : fraction of nodes that are Byzantine
    num_trials    : repetitions per configuration (for averaging)
    extra_fields  : additional columns to append to each row

    Returns
    -------
    list of result dicts
    """
    ProtocolClass = PROTOCOLS[protocol_name]
    rows = []

    for n in node_counts:
        tps_trials = []
        lat_trials = []
        res_trials = []

        for _ in range(num_trials):
            net = NetworkLayer(n, min_latency, max_latency)

            if protocol_name == 'PoW':
                proto = ProtocolClass(net, tx_load,
                                      difficulty=10.0,
                                      byzantine_fraction=byz_fraction)
            else:
                proto = ProtocolClass(net, tx_load,
                                      byzantine_fraction=byz_fraction)

            result = proto.run_consensus()

            # Skip infinite values (protocol failure)
            if (result['tps'] != float('inf') and
                    result['latency_ms'] != float('inf')):
                tps_trials.append(result['tps'])
                lat_trials.append(result['latency_ms'])
                res_trials.append(result['resource_rounds'])

        if not tps_trials:
            continue

        row = {
            'protocol'           : protocol_name,
            'num_nodes'          : n,
            'tps'                : round(float(np.mean(tps_trials)),  4),
            'tps_std'            : round(float(np.std(tps_trials)),   4),
            'latency_ms'         : round(float(np.mean(lat_trials)),  2),
            'latency_std'        : round(float(np.std(lat_trials)),   2),
            'resource_rounds'    : round(float(np.mean(res_trials)),  3),
            'fault_tolerance_pct': proto.fault_tolerance_pct(),
            'tx_load'            : tx_load,
            'network_latency_ms' : round((min_latency + max_latency) / 2, 1),
        }

        if extra_fields:
            row.update(extra_fields)

        rows.append(row)
        print(f"    {protocol_name:5s} | nodes={n:4d} | "
              f"TPS={row['tps']:8.2f} | "
              f"lat={row['latency_ms']:8.1f} ms | "
              f"std±{row['tps_std']:.2f}")

    return rows


# ════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════

def main():
    print("=" * 65)
    print("  Blockchain Consensus Protocol Simulation Framework")
    print("  University of Derby — 7CS997 Independent Studies")
    print("=" * 65)

    m = MeasurementLayer()

    # ── Experiment 1: Scalability ─────────────────────────
    print("\n[EXP 1] Scalability — node count: 10, 50, 100, 500")
    print("-" * 65)
    NODE_COUNTS = [10, 50, 100, 500]
    for name in PROTOCOLS:
        print(f"  {name}:")
        rows = run_experiment(name, NODE_COUNTS,
                              tx_load=100,
                              min_latency=10.0, max_latency=200.0,
                              byz_fraction=0.10, num_trials=5)
        for r in rows:
            m.log(r)
    m.export_csv('exp1_scalability.csv')
    m.clear()

    # ── Experiment 2: Transaction Load ───────────────────
    print("\n[EXP 2] Load — tx per block: 10, 50, 100, 500, 1000")
    print("-" * 65)
    TX_LOADS = [10, 50, 100, 500, 1000]
    for name in PROTOCOLS:
        print(f"  {name}:")
        for tx in TX_LOADS:
            rows = run_experiment(name, [50],
                                  tx_load=tx,
                                  min_latency=10.0, max_latency=200.0,
                                  byz_fraction=0.10, num_trials=5)
            for r in rows:
                m.log(r)
    m.export_csv('exp2_load.csv')
    m.clear()

    # ── Experiment 3: Network Sensitivity ────────────────
    print("\n[EXP 3] Network — latency ranges: low / medium / high")
    print("-" * 65)
    LATENCY_RANGES = [
        (10,  50,  'low'),
        (10,  200, 'medium'),
        (10,  500, 'high'),
    ]
    for name in PROTOCOLS:
        print(f"  {name}:")
        for (mn, mx, label) in LATENCY_RANGES:
            rows = run_experiment(name, [50],
                                  tx_load=100,
                                  min_latency=mn, max_latency=mx,
                                  byz_fraction=0.10, num_trials=5,
                                  extra_fields={'latency_label': label})
            for r in rows:
                m.log(r)
    m.export_csv('exp3_network.csv')
    m.clear()


    print("\n" + "=" * 65)
    print("  All three performance experiments complete.")
    print("  Results saved to: results/")
    print("  Next step: python generate_charts.py")
    print("=" * 65)


if __name__ == '__main__':
    main()
