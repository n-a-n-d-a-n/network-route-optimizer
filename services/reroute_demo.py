"""An offline four-router congestion experiment using the app's algorithms."""
import argparse
import math

from core.algorithms import AStar, BellmanFord, Dijkstra
from core.congestion import CongestionSimulator
from core.topology import NetworkTopology


def experiment(penalty=10.0):
    if not math.isfinite(penalty) or penalty < 0:
        raise ValueError("Choose a finite, non-negative congestion penalty.")
    network = NetworkTopology()
    for via, delay in (("B", 1), ("C", 3)):
        network.add_link("A", via, delay=delay, bandwidth=100)
        network.add_link(via, "D", delay=delay, bandwidth=100)
    simulator = CongestionSimulator(network)
    results = {}
    for stage in ("Baseline", "Congested", "Recovered"):
        if stage == "Congested":
            simulator.apply_congestion_to_link("A", "B", penalty)
        elif stage == "Recovered":
            simulator.reset_congestion()
        runs = [algorithm.compute(network, "A", "D")
                for algorithm in (Dijkstra(), AStar(), BellmanFord())]
        if len({r.cost for r in runs}) != 1:
            raise RuntimeError(f"Shortest-path costs disagree during {stage}")
        results[stage] = runs
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--penalty", type=float, default=10, help="Cost added to link A-B")
    try:
        results = experiment(parser.parse_args().penalty)
    except ValueError as exc:
        parser.error(str(exc))
    for stage, runs in results.items():
        for run in runs:
            print(f"{stage:10} {run.name:13} {' -> '.join(run.path):14} cost {run.cost:.3f}")
