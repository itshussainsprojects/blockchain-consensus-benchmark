"""
measurement_layer.py
====================
Layer 3 — Measurement Layer

Instruments all five KPIs and exports results to CSV.

KPIs measured
-------------
1. Transaction throughput  — transactions per second (TPS)
2. Confirmation latency    — time from broadcast to finalisation (ms)
3. Resource consumption    — computation rounds per consensus round
4. Fault tolerance         — maximum Byzantine fraction survived (%)
5. Scalability gradient    — TPS change per 100-node increase

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

import csv
import os

RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')


class MeasurementLayer:
    """
    Records KPI measurements from every protocol run
    and writes them to structured CSV files.
    """

    # Column schema — consistent across all protocol results
    FIELDS = [
        'protocol',
        'num_nodes',
        'tps',
        'tps_std',
        'latency_ms',
        'latency_std',
        'resource_rounds',
        'fault_tolerance_pct',
        'tx_load',
        'network_latency_ms',
    ]

    def __init__(self):
        self.records = []
        os.makedirs(RESULTS_DIR, exist_ok=True)

    # ── Logging ──────────────────────────────────────────────

    def log(self, row: dict):
        """
        Append one result row.
        Row must contain all keys listed in FIELDS.
        """
        self.records.append(row)

    def clear(self):
        """Reset records (call between experiments if needed)."""
        self.records = []

    # ── Export ───────────────────────────────────────────────

    def export_csv(self, filename: str):
        """Write all logged records to CSV in the results/ folder."""
        if not self.records:
            print(f"  [WARN] No records to save for {filename}")
            return

        path = os.path.join(RESULTS_DIR, filename)
        with open(path, 'w', newline='') as f:
            writer = csv.DictWriter(
                f,
                fieldnames=self.FIELDS,
                extrasaction='ignore'
            )
            writer.writeheader()
            writer.writerows(self.records)

        print(f"  [CSV] {len(self.records):3d} rows → results/{filename}")

    def __len__(self):
        return len(self.records)

    def __repr__(self):
        return f"MeasurementLayer({len(self.records)} records)"
