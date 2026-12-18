"""
generate_charts.py
==================
Chart Generator

Reads CSV results from the results/ folder and produces
five publication-quality charts for the interim demo
video and final dissertation.

Run AFTER consensus_simulator.py has completed.

Usage
-----
    python generate_charts.py

Output
------
    charts/chart1_scalability_tps.png
    charts/chart2_scalability_latency.png
    charts/chart3_load_tps.png
    charts/chart4_adversarial.png
    charts/chart5_summary_bar.png

Supervisor: Tatiana Shmeleva
University: University of Derby — 7CS997
"""

import csv
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

RESULTS_DIR = os.path.join(os.path.dirname(__file__), 'results')
CHARTS_DIR  = os.path.join(os.path.dirname(__file__), 'charts')
os.makedirs(CHARTS_DIR, exist_ok=True)

# ── Consistent academic colour palette ───────────────────────
COLOURS = {
    'PoW' : '#1F3864',
    'PoS' : '#2563EB',
    'DPoS': '#0D9488',
    'PBFT': '#7C3AED',
}
MARKERS = {
    'PoW': 'o', 'PoS': 's', 'DPoS': '^', 'PBFT': 'D',
}
PROTOCOLS = ['PoW', 'PoS', 'DPoS', 'PBFT']


# ── Helpers ──────────────────────────────────────────────────

def read_csv(filename: str) -> list:
    path = os.path.join(RESULTS_DIR, filename)
    if not os.path.exists(path):
        print(f"  [WARN] {filename} not found — run simulator first.")
        return []
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def group_by_protocol(rows, x_key, y_key):
    """Collect x and y values per protocol."""
    data = {p: {'x': [], 'y': [], 'std': []} for p in PROTOCOLS}
    std_key = y_key + '_std'
    for r in rows:
        p = r.get('protocol')
        if p in data:
            data[p]['x'].append(float(r[x_key]))
            data[p]['y'].append(float(r[y_key]))
            data[p]['std'].append(float(r.get(std_key, 0)))
    return data


def style_axes(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=12.5, fontweight='bold',
                 color='#1F3864', pad=10)
    ax.set_xlabel(xlabel, fontsize=10.5, color='#374151', labelpad=6)
    ax.set_ylabel(ylabel, fontsize=10.5, color='#374151', labelpad=6)
    ax.tick_params(colors='#374151', labelsize=9)
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['left', 'bottom']:
        ax.spines[spine].set_color('#CBD5E1')
    ax.set_facecolor('#F8FAFC')
    ax.grid(axis='y', linestyle='--', alpha=0.45, color='#CBD5E1')


def save(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"  [CHART] {name}")


# ════════════════════════════════════════════════════════════
# CHART 1 — Scalability: TPS vs Node Count
# ════════════════════════════════════════════════════════════
def chart1_scalability_tps():
    rows = read_csv('exp1_scalability.csv')
    if not rows:
        return
    data = group_by_protocol(rows, 'num_nodes', 'tps')

    fig, ax = plt.subplots(figsize=(9, 5.5))
    fig.patch.set_facecolor('white')

    for p in PROTOCOLS:
        d = data[p]
        if not d['x']:
            continue
        xs  = np.array(d['x'])
        ys  = np.array(d['y'])
        std = np.array(d['std'])
        idx = np.argsort(xs)
        ax.plot(xs[idx], ys[idx],
                f'-{MARKERS[p]}', color=COLOURS[p],
                linewidth=2.2, markersize=7, label=p, zorder=3)
        ax.fill_between(xs[idx],
                        (ys - std)[idx], (ys + std)[idx],
                        color=COLOURS[p], alpha=0.10)

    style_axes(ax,
               'Experiment 1: Transaction Throughput vs Network Size',
               'Number of Nodes', 'Throughput (TPS)')
    ax.legend(fontsize=10, framealpha=0.92,
              edgecolor='#CBD5E1', loc='best')
    save(fig, 'chart1_scalability_tps.png')


# ════════════════════════════════════════════════════════════
# CHART 2 — Scalability: Latency vs Node Count
# ════════════════════════════════════════════════════════════
def chart2_scalability_latency():
    rows = read_csv('exp1_scalability.csv')
    if not rows:
        return
    data = group_by_protocol(rows, 'num_nodes', 'latency_ms')

    fig, ax = plt.subplots(figsize=(9, 5.5))
    fig.patch.set_facecolor('white')

    for p in PROTOCOLS:
        d = data[p]
        if not d['x']:
            continue
        xs  = np.array(d['x'])
        ys  = np.array(d['y'])
        std = np.array(d['std'])
        idx = np.argsort(xs)
        ax.plot(xs[idx], ys[idx],
                f'-{MARKERS[p]}', color=COLOURS[p],
                linewidth=2.2, markersize=7, label=p, zorder=3)
        ax.fill_between(xs[idx],
                        (ys - std)[idx], (ys + std)[idx],
                        color=COLOURS[p], alpha=0.10)

    style_axes(ax,
               'Experiment 1: Confirmation Latency vs Network Size',
               'Number of Nodes', 'Latency (ms)')
    ax.legend(fontsize=10, framealpha=0.92,
              edgecolor='#CBD5E1', loc='best')
    save(fig, 'chart2_scalability_latency.png')


# ════════════════════════════════════════════════════════════
# CHART 3 — Load: TPS vs Transaction Load
# ════════════════════════════════════════════════════════════
def chart3_load_tps():
    rows = read_csv('exp2_load.csv')
    if not rows:
        return
    data = group_by_protocol(rows, 'tx_load', 'tps')

    fig, ax = plt.subplots(figsize=(9, 5.5))
    fig.patch.set_facecolor('white')

    for p in PROTOCOLS:
        d = data[p]
        if not d['x']:
            continue
        xs  = np.array(d['x'])
        ys  = np.array(d['y'])
        idx = np.argsort(xs)
        ax.plot(xs[idx], ys[idx],
                f'-{MARKERS[p]}', color=COLOURS[p],
                linewidth=2.2, markersize=7, label=p)

    style_axes(ax,
               'Experiment 2: Throughput vs Transaction Load  (50 nodes)',
               'Transactions per Block', 'Throughput (TPS)')
    ax.legend(fontsize=10, framealpha=0.92,
              edgecolor='#CBD5E1', loc='upper left')
    save(fig, 'chart3_load_tps.png')


# ════════════════════════════════════════════════════════════
# CHART 4 — Adversarial: TPS vs Byzantine Fraction
# ════════════════════════════════════════════════════════════


# ════════════════════════════════════════════════════════════
# CHART 5 — Summary Bar: KPIs at 50 nodes
# ════════════════════════════════════════════════════════════
def chart5_summary_bar():
    rows = read_csv('exp1_scalability.csv')
    if not rows:
        return

    target = [r for r in rows if int(r['num_nodes']) == 50]
    if not target:
        target = rows

    labels = []
    tps_v, lat_v, res_v = [], [], []

    for p in PROTOCOLS:
        match = [r for r in target if r['protocol'] == p]
        if not match:
            continue
        labels.append(p)
        tps_v.append(float(match[0]['tps']))
        lat_v.append(float(match[0]['latency_ms']))
        res_v.append(float(match[0]['resource_rounds']))

    colours = [COLOURS[p] for p in labels]
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    fig.patch.set_facecolor('white')
    fig.suptitle(
        'KPI Comparison at 50 Nodes — All Four Protocols',
        fontsize=13, fontweight='bold', color='#1F3864', y=1.03
    )

    for ax, vals, title, ylabel in zip(
            axes,
            [tps_v, lat_v, res_v],
            ['Throughput (TPS)', 'Latency (ms)', 'Resource Rounds'],
            ['TPS', 'ms', 'rounds']):

        bars = ax.bar(labels, vals, color=colours,
                      width=0.5, edgecolor='white', linewidth=1.3)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + max(vals) * 0.02,
                    f'{v:.1f}',
                    ha='center', va='bottom',
                    fontsize=9, color='#1F3864', fontweight='bold')
        style_axes(ax, title, 'Protocol', ylabel)

    plt.tight_layout()
    save(fig, 'chart5_summary_bar.png')


# ════════════════════════════════════════════════════════════

if __name__ == '__main__':
    print("=" * 55)
    print("  Generating charts from experiment results...")
    print("=" * 55)
    chart1_scalability_tps()
    chart2_scalability_latency()
    chart3_load_tps()
    chart5_summary_bar()
    print("\n  Done. Charts saved to: charts/")
    print("=" * 55)
