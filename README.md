# Blockchain Consensus Performance Benchmark

A Python simulation comparing **PoW, PoS, DPoS, and PBFT** under one measurement setup. It answers a specific engineering question: how do node count, transaction load, and simulated network delay change throughput and time to confirmation?

![Historical simulated throughput versus network size](charts/throughput-by-network-size.png)

## Problem

A throughput number from one consensus protocol is hard to compare with a number from a different workload or network. The project models the protocols behind one interface and measures them with the same instrumentation.

## Approach

1. A synthetic network layer models node-to-node delays. It does not call or connect to a live blockchain.
2. Four protocol implementations share a common interface. The benchmark varies one setting at a time: network size, transactions per block, or simulated delay.
3. A measurement layer records transaction throughput, confirmation latency, and resource rounds. The plotting script reads the generated CSVs and makes the performance figures.

| Performance sweep | Settings |
|---|---|
| Network size | 10, 50, 100, 500 nodes |
| Transaction load | 10, 50, 100, 500, 1,000 transactions per block |
| Network delay | Low, medium, and high simulated delay profiles |

## What the saved run showed

At 50 nodes in the saved comparison, PoS recorded **334.3 simulated TPS at 299.3 ms** and PBFT **316.1 TPS at 316.4 ms**. The load sweep shows the ranking shift as the assumed workload changes. These are **outputs of the model**, not measurements from production chains. Protocol simplifications, delay assumptions, and workload settings limit what the figures can predict.

[Latency by network size](charts/latency-by-network-size.png) · [Throughput under transaction load](charts/throughput-by-load.png) · [50-node KPI comparison](charts/kpis-at-50-nodes.png)

## Run the performance benchmark

Install `requirements.txt`, run `python consensus_simulator.py`, then `python generate_charts.py`. CSVs and figures are generated locally. This portfolio version excludes the adversarial experiment, academic documents, and identifying submission metadata.
