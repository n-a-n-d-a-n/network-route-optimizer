# Congestion-Aware Route Optimizer

[![Routing checks](https://github.com/n-a-n-d-a-n/network-route-optimizer/actions/workflows/routing.yml/badge.svg)](https://github.com/n-a-n-d-a-n/network-route-optimizer/actions/workflows/routing.yml)

When should a router switch to a different path? This computer networks project lets you change link costs, compare ten algorithms and inspect forwarding tables in a Flask console.

## Reproduce a route change

The offline demo needs only Python and NetworkX. From the repository root, run

```sh
python -m pip install "networkx>=3.1"
python -m services.reroute_demo
```

Dijkstra, A* and Bellman–Ford evaluate the same four-router graph at each step.

| Stage | Route | Cost | Why it wins |
| --- | --- | ---: | --- |
| Baseline | A → B → D | 22 | Both links through B cost 11. The alternative costs 26. |
| Add 10 to A–B | A → C → D | 26 | The original path now costs 32. |
| Clear congestion | A → B → D | 22 | Both links through B return to their original costs. |

Try `python -m services.reroute_demo --penalty 3`. The route through B now costs 25 and stays cheaper. At a penalty of 4, both routes tie.

Run `python -m services.reroute_demo --penalty 4` to see the tie. The path through B costs 22 + 4 and the path through C costs 26. The algorithms can return different next hops while agreeing on the optimal cost. After congestion clears, all three should return to B at cost 22. The [regression test](test_reroute_demo.py) checks both conditions.

Each link contributes `delay + congestion + 1000 / bandwidth`. These are simulation scores. A* estimates remaining cost by multiplying the fewest possible hops by the cheapest link cost. A link can reduce the remaining hop count by at most one, so this estimate never exceeds the cost of the remaining trip.

[Demo source](services/reroute_demo.py) · [Routing tests](test_reroute_demo.py) · [Architecture](docs/architecture.md)

## Features

- **10 routing algorithms** - Dijkstra, Bellman-Ford, A\*, Floyd-Warshall, OSPF, Widest Path, BFS, DFS, Greedy Best-First, Simulated Annealing
- **Live congestion simulation** - apply congestion to links and watch algorithms reroute in real time
- **Packet Analyzer** - simulate realistic TCP/UDP/ICMP/DNS/TLS packet captures with per-session statistics
- **IP Route Analyzer** - simulated ISP-grade traceroute enriched with live ASN, ping, and DNS data
- **Health Report** - live interface stats, congestion cascade analysis, routing protocol recommendations
- **Routing Tables** - per-router forwarding tables generated from the current topology

---

## Run the web console

Use Python 3.12 to match the automated checks.

```sh
git clone https://github.com/n-a-n-d-a-n/network-route-optimizer.git
cd network-route-optimizer
python -m venv .venv
```

Activate with `source .venv/bin/activate` on Linux or macOS. On Windows PowerShell use `.\.venv\Scripts\Activate.ps1`. Then run

```sh
python -m pip install -r requirements.txt
python app.py
```

Open [localhost:5000](http://localhost:5000). For the same demo, add A–B and B–D with delay 1, A–C and C–D with delay 3 and bandwidth 100 on every link. Compute A to D, add congestion to A–B and compute again.

The Flask console shares a topology in memory across visitors to the same process. Use a local instance for independent experiments. Packet captures and hop sequences are simulated. Optional diagnostics can use live network services. The offline demo uses neither the web server nor external lookups.

## Environment Variables

All variables are optional. The app runs fine without setting any of them.

| Variable | Default | Description |
|---|---|---|
| `CN_SECRET_KEY` | `kavach-congestion-aware-g10-dev` | Flask session secret key. Set a strong random value in production. |
| `CN_DEBUG` | `false` | Set to `true` to enable Flask's interactive debugger. Never use in production. |
| `CN_PORT` | `5000` | Port the app listens on. |

Example:
```bash
CN_PORT=8080 python3 app.py
```

---

## Running tests

```sh
python -m pip install pytest
python -m pytest -q
```

The suite checks A* against independent NetworkX shortest paths, including disconnected routers. It also covers route recovery, symmetric congestion, forwarding tables and subnet boundaries.

For runtime measurements on randomly generated graphs run `python -m services.benchmark_service`. Timings vary by machine and topology.

## Project Structure

```
network-route-optimizer/
├── app.py                        # Flask application — all routes and API endpoints
├── requirements.txt
├── README.md
│
├── core/                         # Core networking logic
│   ├── algorithms.py             # All 10 routing algorithm implementations
│   ├── topology.py               # Network graph (adjacency list + NetworkX mirror)
│   ├── packet_analyzer.py        # Packet capture simulation
│   ├── ip_network.py             # IP validation, traceroute simulation, subnet tools
│   ├── real_network.py           # Live DNS, ping, ASN lookup, HTTPS probe, interface stats
│   ├── congestion.py             # Congestion simulator
│   ├── routing_table.py          # Per-router forwarding table generator
│   ├── routing_algorithms.py     # Dijkstra used by routing table generator
│   ├── bellman_ford.py           # Standalone Bellman-Ford (used by routing table)
│   ├── visualization.py          # NetworkX/Matplotlib graph image generator
│   └── topology_generator.py    # Random topology generator (used by benchmark)
│
├── services/                     # Business logic layer
│   ├── route_service.py          # Main service — wraps topology, algorithms, comparison
│   ├── report_service.py         # Health report generation
│   ├── ip_tools.py               # Subnet analysis, NAT simulation, routing necessity
│   ├── routing_analysis.py       # Protocol mapping, RIP warnings, cascade analysis
│   ├── reroute_demo.py           # Reproducible offline congestion experiment
│   └── benchmark_service.py     # Standalone algorithm timing benchmark (not used by app)
│
├── templates/                    # Jinja2 HTML templates
│   ├── index.html                # Main page — topology builder, route controls
│   ├── result.html               # Topology route results
│   ├── ip_result.html            # IP route / traceroute results
│   ├── packet_analyzer.html      # Packet capture UI
│   ├── routing_table.html        # Routing table viewer
│   └── report.html               # Network health report
│
├── static/
│   └── network.png               # Auto-generated topology graph image
│
├── docs/
│   └── architecture.md           # System architecture and design notes
│
└── test_*.py                     # Test files
```
