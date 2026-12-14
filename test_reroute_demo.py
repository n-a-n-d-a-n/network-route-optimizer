import random

import networkx as nx
import pytest

from core.algorithms import AStar
from core.congestion import CongestionSimulator
from core.topology import NetworkTopology
from services.reroute_demo import experiment


def test_astar_does_not_overestimate_a_cheap_detour():
    network = NetworkTopology()
    network.add_link("A", "D", delay=0.015, bandwidth=100000)
    network.add_link("A", "B", delay=0, bandwidth=100000)
    network.add_link("B", "D", delay=0, bandwidth=100000)
    route = AStar().compute(network, "A", "D")
    assert route.path == ["A", "B", "D"]
    assert route.cost == 0.020


def test_astar_matches_independent_shortest_paths():
    rng = random.Random(42)
    network = NetworkTopology()
    nodes = list("ABCDEFGH")
    for i, src in enumerate(nodes):
        network.add_router(src)
        for dst in nodes[:i]:
            if rng.random() < 0.5:
                network.add_link(src, dst, delay=rng.random(), bandwidth=rng.randint(1000, 90000))
    network.add_router("isolated")
    graph = network.get_nx_graph()
    for src in graph:
        costs = nx.single_source_dijkstra_path_length(graph, src)
        for dst in graph:
            route = AStar().compute(network, src, dst)
            if dst not in costs:
                assert route.path == []
                continue
            assert route.path[0] == src and route.path[-1] == dst
            assert route.cost == round(costs[dst], 3)
            assert nx.path_weight(graph, route.path, "weight") == pytest.approx(costs[dst])


def test_random_load_is_shared_by_both_directions(monkeypatch):
    network = NetworkTopology()
    network.add_link("B", "A")
    network.add_link("C", "B")
    draws = iter([1, 3])
    monkeypatch.setattr(random, "uniform", lambda *args: next(draws))
    CongestionSimulator(network).apply_random_congestion()
    amounts = []
    for src, dst in [("A", "B"), ("B", "C")]:
        amount = network.get_link(src, dst).congestion
        amounts.append(amount)
        assert network.get_link(dst, src).congestion == amount
        assert network.get_nx_graph()[src][dst]["weight"] == 11 + amount
    assert sorted(amounts) == [1, 3]


@pytest.mark.parametrize("penalty,via,cost", [(0, "B", 22), (3, "B", 25), (10, "C", 26)])
def test_reroute_and_recovery(penalty, via, cost):
    rows = experiment(penalty)
    for stage, runs in rows.items():
        assert len(runs) == 3
        for result in runs:
            assert result.path == ["A", via if stage == "Congested" else "B", "D"]
            assert result.cost == (cost if stage == "Congested" else 22)


@pytest.mark.parametrize("invalid", [-1, float("inf"), float("nan")])
def test_bad_penalty(invalid):
    with pytest.raises(ValueError):
        experiment(invalid)


def test_tied_routes_allow_either_optimal_path():
    """At penalty 4 either route is valid, regardless of tie breaking."""
    rows = experiment(4)
    for result in rows["Congested"]:
        assert result.cost == 26
        assert result.path in (["A", "B", "D"], ["A", "C", "D"])
    for result in rows["Recovered"]:
        assert result.cost == 22
        assert result.path == ["A", "B", "D"]
