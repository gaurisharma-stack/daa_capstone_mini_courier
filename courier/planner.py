"""Integration of all phases into one pipeline."""
import time
from .graph import Graph
from .models import Parcel
from .sorting import merge_sort
from .knapsack import knapsack_dp, knapsack_value_only
from .tsp import (stop_distance_matrix, nearest_neighbour, tour_length,
                  two_opt, expand_route)


def load_dataset(path):
    import json
    with open(path) as f:
        d = json.load(f)
    graph = Graph.from_edges(d["nodes"], d["edges"])
    parcels = [Parcel(**p) for p in d["parcels"]]
    return graph, parcels, d["depot"], d["capacity"]


def plan(graph, parcels, depot, capacity, keep_table=True, use_two_opt=False):
    """Run the whole pipeline; returns a dict of results and per-step timings."""
    t = {}
    r = {}

    s = time.perf_counter()
    ordered = merge_sort(parcels, key=Parcel.sort_key)           # Phase 2a
    t["sort"] = time.perf_counter() - s

    s = time.perf_counter()
    weights = [p.weight for p in ordered]
    values = [p.value for p in ordered]
    if keep_table:
        best, idx, table = knapsack_dp(weights, values, capacity)  # Phase 2b
    else:
        best, idx, table = knapsack_value_only(weights, values, capacity), [], None
    t["knapsack"] = time.perf_counter() - s
    chosen = [ordered[i] for i in idx]

    stops = [depot] + sorted({p.dest for p in chosen if p.dest != depot})
    s = time.perf_counter()
    matrix, prevs = stop_distance_matrix(graph, stops)             # Phase 3 (Dijkstra x k)
    t["dijkstra"] = time.perf_counter() - s

    s = time.perf_counter()
    tour = nearest_neighbour(matrix, depot, stops)                 # Phase 3 (NN-TSP)
    t["tsp"] = time.perf_counter() - s
    nn_len = tour_length(matrix, tour)
    if use_two_opt:
        tour = two_opt(matrix, tour)

    r.update(ordered=ordered, best_value=best, chosen=chosen, table=table,
             stops=stops, matrix=matrix, tour=tour, nn_length=nn_len,
             length=tour_length(matrix, tour),
             full_route=expand_route(prevs, tour), timings=t,
             unselected=[p for p in ordered if p not in chosen],
             capacity=capacity)
    return r
