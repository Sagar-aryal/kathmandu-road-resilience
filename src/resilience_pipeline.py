"""
Topological Vulnerability and Spectral Resilience Optimization
of the Central Kathmandu Road Network

Author: Sagar Aryal (sa5322895@gmail.com)
"""

import math
import random
from pathlib import Path

import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd

CENTER_LAT, CENTER_LON = 27.6947, 85.3198
RADIUS_M = 2000
SPLIT_LAT = 27.695
RANDOM_SEEDS = [10, 20, 30, 40, 50]
N_LANDMARKS = 350
MAX_REMOVAL_FRAC = 0.15
N_STEPS = 15
MAX_LINK_M = 300.0
BUDGET_K = 5


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute Haversine distance in meters between two WGS84 coordinates."""
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def build_kathmandu_graph() -> nx.Graph:
    """Extract central Kathmandu drivable street network and build weighted simple graph."""
    G_raw = ox.graph_from_point((CENTER_LAT, CENTER_LON), dist=RADIUS_M, network_type="drive")
    G_undir = ox.convert.to_undirected(G_raw)

    G = nx.Graph()
    for u, v, data in G_undir.edges(data=True):
        if u == v:
            continue
        length_m = float(data.get("length", 1.0))
        if G.has_edge(u, v):
            if length_m < G[u][v]["weight"]:
                G[u][v]["weight"] = length_m
        else:
            G.add_edge(u, v, weight=length_m)

    largest_cc = max(nx.connected_components(G), key=len)
    G = G.subgraph(largest_cc).copy()

    for n in G.nodes():
        G.nodes[n]["x"] = float(G_raw.nodes[n]["x"])
        G.nodes[n]["y"] = float(G_raw.nodes[n]["y"])

    return G


def physical_global_efficiency(G: nx.Graph, landmarks: list) -> float:
    """Compute Physical Global Network Efficiency (km^-1) using fixed landmark sources."""
    n = G.number_of_nodes()
    if n < 2:
        return 0.0

    inv_dist_sum = 0.0
    valid_sources = 0
    for src in landmarks:
        if src not in G:
            continue
        valid_sources += 1
        lengths = nx.single_source_dijkstra_path_length(G, src, weight="weight")
        for dst, dist_m in lengths.items():
            if dst != src and dist_m > 0:
                inv_dist_sum += 1000.0 / dist_m

    if valid_sources == 0:
        return 0.0
    return inv_dist_sum / (valid_sources * (n - 1))


def simulate_node_removals(G: nx.Graph, ranked_nodes: list, landmarks: list) -> list:
    """Evaluate efficiency across 15 incremental node-removal steps up to 15%."""
    n_total = G.number_of_nodes()
    max_remove = int(round(MAX_REMOVAL_FRAC * n_total))
    steps = np.linspace(0, max_remove, N_STEPS + 1, dtype=int)

    G_sim = G.copy()
    removed_so_far = 0
    results = []

    for target_removed in steps:
        to_remove = ranked_nodes[removed_so_far:target_removed]
        G_sim.remove_nodes_from(to_remove)
        removed_so_far = target_removed
        eff = physical_global_efficiency(G_sim, landmarks)
        results.append((target_removed / n_total * 100.0, eff))

    return results


def find_fiedler_links(G: nx.Graph, hub_node: int, k: int = 5, max_dist_m: float = 300.0) -> pd.DataFrame:
    """Identify top k constrained links maximizing first-order algebraic connectivity gain."""
    core_nodes = nx.single_source_shortest_path_length(G, hub_node, cutoff=16).keys()
    G_core = G.subgraph(core_nodes).copy()

    nodes = list(G_core.nodes())
    candidates = []
    for i in range(len(nodes)):
        u = nodes[i]
        lat1, lon1 = G_core.nodes[u]["y"], G_core.nodes[u]["x"]
        for j in range(i + 1, len(nodes)):
            v = nodes[j]
            if G_core.has_edge(u, v):
                continue
            lat2, lon2 = G_core.nodes[v]["y"], G_core.nodes[v]["x"]
            d = haversine_m(lat1, lon1, lat2, lon2)
            if d <= max_dist_m:
                candidates.append((u, v, d))

    print(f"Core optimization subgraph: N={G_core.number_of_nodes()}, feasible candidates={len(candidates)}")

    selected = []
    for step in range(1, k + 1):
        fv = nx.fiedler_vector(G_core, method="lanczos", seed=42)
        node_to_fv = dict(zip(G_core.nodes(), fv))

        best_pair = None
        best_score = -1.0
        for u, v, d in candidates:
            if G_core.has_edge(u, v):
                continue
            score = (node_to_fv[u] - node_to_fv[v]) ** 2
            if score > best_score:
                best_score = score
                best_pair = (u, v, d)

        if best_pair is None:
            break

        u, v, d = best_pair
        G_core.add_edge(u, v, weight=d)
        selected.append({
            "link_id": step,
            "length_m": round(d, 1),
            "start_lat": round(G_core.nodes[u]["y"], 4),
            "start_lon": round(G_core.nodes[u]["x"], 4),
            "end_lat": round(G_core.nodes[v]["y"], 4),
            "end_lon": round(G_core.nodes[v]["x"], 4),
        })

    return pd.DataFrame(selected)


def main() -> None:
    print("1. Extracting central Kathmandu street network from OpenStreetMap...")
    G = build_kathmandu_graph()
    n_nodes, n_edges = G.number_of_nodes(), G.number_of_edges()
    avg_k = (2 * n_edges) / n_nodes
    print(f"   Full Graph: N={n_nodes}, M={n_edges}, <k>={avg_k:.2f}")

    rng = random.Random(42)
    landmarks = rng.sample(list(G.nodes()), min(N_LANDMARKS, n_nodes))
    base_eff = physical_global_efficiency(G, landmarks)
    print(f"   Baseline Physical Efficiency: {base_eff:.4f} km^-1")

    print("2. Computing distance-weighted betweenness centrality (k=150 pivots)...")
    bc = nx.betweenness_centrality(G, k=150, weight="weight", seed=42)
    targeted_order = sorted(bc.keys(), key=lambda x: bc[x], reverse=True)
    hub_node = targeted_order[0]

    print("3. Running failure simulations (Random vs. Targeted)...")
    targeted_curve = simulate_node_removals(G, targeted_order, landmarks)
    random_curves = []
    for seed in RANDOM_SEEDS:
        r_order = list(G.nodes())
        random.Random(seed).shuffle(r_order)
        random_curves.append([eff for _, eff in simulate_node_removals(G, r_order, landmarks)])

    rand_15 = np.mean([c[-1] for c in random_curves])
    rand_15_sd = np.std([c[-1] for c in random_curves])
    targ_15 = targeted_curve[-1][1]
    print(f"   15% Random Closure:   {rand_15:.4f} +/- {rand_15_sd:.4f} km^-1")
    print(f"   15% Targeted Closure: {targ_15:.4f} km^-1 ({(targ_15 - base_eff) / base_eff * 100:.1f}%)")

    print("4. Partitioning North vs. South sub-zones...")
    north_nodes = [n for n, d in G.nodes(data=True) if d["y"] > SPLIT_LAT]
    south_nodes = [n for n, d in G.nodes(data=True) if d["y"] <= SPLIT_LAT]
    G_north = G.subgraph(max(nx.connected_components(G.subgraph(north_nodes)), key=len)).copy()
    G_south = G.subgraph(max(nx.connected_components(G.subgraph(south_nodes)), key=len)).copy()
    print(f"   Northern Grid: N={G_north.number_of_nodes()}, M={G_north.number_of_edges()}")
    print(f"   Southern Corridor: N={G_south.number_of_nodes()}, M={G_south.number_of_edges()}")

    print(f"5. Running Spectral Fiedler optimization (k={BUDGET_K}, <= {MAX_LINK_M} m)...")
    df_links = find_fiedler_links(G, hub_node, k=BUDGET_K, max_dist_m=MAX_LINK_M)

    out_dir = Path("data")
    out_dir.mkdir(exist_ok=True)
    df_links.to_csv(out_dir / "fiedler_links.csv", index=False)
    print("\nSaved optimal links to data/fiedler_links.csv:")
    print(df_links.to_string(index=False))


if __name__ == "__main__":
    main()
