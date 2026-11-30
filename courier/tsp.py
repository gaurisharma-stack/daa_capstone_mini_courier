"""Phase 3b - Route planning: nearest-neighbour TSP approximation.

Pipeline: Dijkstra from every stop -> complete distance matrix between stops
-> nearest-neighbour tour (+ optional 2-opt) -> expand into real road path.
"""
from itertools import permutations
from .graph import build_path


def stop_distance_matrix(graph, stops):
    """Run Dijkstra once from each stop. Returns (matrix, prev_by_stop)."""
    matrix, prevs = {}, {}
    for s in stops:
        dist, prev = graph.dijkstra(s)
        prevs[s] = prev
        matrix[s] = {t: dist[t] for t in stops}
    return matrix, prevs


def nearest_neighbour(matrix, start, stops):
    """Greedy TSP: always go to the closest unvisited stop. O(k^2).

    Not optimal, but on metric inputs the tour is within O(log k) of optimal.
    Returns a closed tour [start, ..., start].
    """
    unvisited = set(stops) - {start}
    tour, cur = [start], start
    while unvisited:
        nxt = min(unvisited, key=lambda s: (matrix[cur][s], s))
        tour.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    tour.append(start)
    return tour


def tour_length(matrix, tour):
    return sum(matrix[a][b] for a, b in zip(tour, tour[1:]))


def two_opt(matrix, tour):
    """Optional improvement (Phase 4): reverse segments while it shortens the tour."""
    best = list(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                a, b, c, d = best[i - 1], best[i], best[j], best[j + 1]
                if matrix[a][c] + matrix[b][d] < matrix[a][b] + matrix[c][d]:
                    best[i:j + 1] = reversed(best[i:j + 1])
                    improved = True
    return best


def brute_force_tsp(matrix, start, stops):
    """Exact optimum by trying every order, O(k!). Only for k <= 9 (validation)."""
    others = [s for s in stops if s != start]
    best_len, best_tour = float("inf"), None
    for perm in permutations(others):
        t = [start, *perm, start]
        L = tour_length(matrix, t)
        if L < best_len:
            best_len, best_tour = L, t
    return best_len, best_tour


def expand_route(prevs, tour):
    """Turn the stop-to-stop tour into the full list of road nodes visited."""
    full = [tour[0]]
    for a, b in zip(tour, tour[1:]):
        full.extend(build_path(prevs[a], a, b)[1:])
    return full
