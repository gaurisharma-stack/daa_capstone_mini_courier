"""Phase 4 - runtime experiments. Writes CSVs + PNG charts into outputs/."""
import csv
import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier.models import Parcel
from courier.sorting import merge_sort, quick_sort, insertion_sort
from courier.knapsack import knapsack_dp, knapsack_value_only, knapsack_greedy
from courier.graph import random_connected_graph
from courier.tsp import (stop_distance_matrix, nearest_neighbour, two_opt,
                         tour_length, brute_force_tsp)
from courier.planner import plan


def timeit(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        s = time.perf_counter(); fn(); best = min(best, time.perf_counter() - s)
    return best * 1000  # ms


def rand_parcels(n, nodes, seed):
    rng = random.Random(seed)
    return [Parcel(f"P{i}", rng.randrange(1, nodes), rng.randint(1, 15),
                   rng.randint(1, 5), rng.randint(1, 24)) for i in range(n)]


def save_csv(name, header, rows):
    with open(f"outputs/{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def chart(name, title, xlabel, x, series, log=False):
    plt.figure(figsize=(6.5, 4.2))
    for label, ys in series.items():
        plt.plot(x, ys, marker="o", label=label)
    plt.title(title); plt.xlabel(xlabel); plt.ylabel("Time (ms)")
    if log:
        plt.yscale("log")
    plt.grid(alpha=.3); plt.legend(); plt.tight_layout()
    plt.savefig(f"outputs/{name}.png", dpi=150); plt.close()


def main():
    summary = {}
    # ---- 1. Sorting ------------------------------------------------
    sizes = [100, 500, 1000, 2000, 4000]
    rows, ser = [], {"Merge sort": [], "Quick sort": [], "Insertion sort": []}
    for n in sizes:
        ps = rand_parcels(n, 50, n)
        t = [timeit(lambda: merge_sort(ps, Parcel.sort_key)),
             timeit(lambda: quick_sort(ps, Parcel.sort_key)),
             timeit(lambda: insertion_sort(ps, Parcel.sort_key), repeat=1)]
        for k, v in zip(ser, t): ser[k].append(v)
        rows.append([n, *[round(v, 3) for v in t]])
        print("sort", n, [round(v, 2) for v in t])
    save_csv("runtime_sorting", ["n", "merge_ms", "quick_ms", "insertion_ms"], rows)
    chart("chart_sorting", "Sorting parcels: runtime vs number of parcels",
          "Number of parcels (n)", sizes, ser, log=True)

    # ---- 2. Knapsack -------------------------------------------------
    ns = [50, 100, 200, 400, 800]
    cap = 300
    rows, ser = [], {"DP with table O(nW)": [], "DP 1-D array O(W) space": [], "Greedy O(n log n)": []}
    for n in ns:
        ps = rand_parcels(n, 50, n)
        w, v = [p.weight for p in ps], [p.value for p in ps]
        t = [timeit(lambda: knapsack_dp(w, v, cap), 1),
             timeit(lambda: knapsack_value_only(w, v, cap), 1),
             timeit(lambda: knapsack_greedy(w, v, cap))]
        for k, x in zip(ser, t): ser[k].append(x)
        opt, gr = knapsack_value_only(w, v, cap), knapsack_greedy(w, v, cap)[0]
        rows.append([n, *[round(x, 3) for x in t], opt, gr])
        print("knap", n, [round(x, 2) for x in t], "opt", opt, "greedy", gr)
    save_csv("runtime_knapsack", ["n", "dp_table_ms", "dp_1d_ms", "greedy_ms", "dp_value", "greedy_value"], rows)
    chart("chart_knapsack", f"Knapsack: runtime vs parcels (capacity W={cap})",
          "Number of parcels (n)", ns, ser)

    # ---- 3. Dijkstra ------------------------------------------------
    vs = [50, 100, 200, 400, 800, 1600]
    rows, ser = [], {"Heap Dijkstra O((V+E)logV)": [], "Array Dijkstra O(V^2)": []}
    for n in vs:
        g = random_connected_graph(n, 2 * n, seed=n)
        t = [timeit(lambda: g.dijkstra(0)), timeit(lambda: g.dijkstra_array(0))]
        for k, x in zip(ser, t): ser[k].append(x)
        rows.append([n, len(g.edges()), *[round(x, 3) for x in t]])
        print("dijk", n, [round(x, 2) for x in t])
    save_csv("runtime_dijkstra", ["V", "E", "heap_ms", "array_ms"], rows)
    chart("chart_dijkstra", "Dijkstra (single source): runtime vs graph size",
          "Number of nodes (V)", vs, ser)

    # ---- 4. TSP: quality + runtime ------------------------------------
    rows = []
    ratios = []
    for seed in range(20):                       # quality vs exact optimum (k = 8)
        g = random_connected_graph(40, 60, seed=100 + seed)
        stops = [0] + random.Random(seed).sample(range(1, 40), 7)
        m, _ = stop_distance_matrix(g, stops)
        opt, _ = brute_force_tsp(m, 0, stops)
        nn = tour_length(m, nearest_neighbour(m, 0, stops))
        t2 = tour_length(m, two_opt(m, nearest_neighbour(m, 0, stops)))
        ratios.append((nn / opt, t2 / opt))
    avg_nn = sum(r[0] for r in ratios) / len(ratios)
    avg_2 = sum(r[1] for r in ratios) / len(ratios)
    worst_nn = max(r[0] for r in ratios)
    print(f"TSP quality over 20 graphs (8 stops): NN avg ratio {avg_nn:.3f} "
          f"(worst {worst_nn:.3f}), NN+2opt {avg_2:.3f}")
    summary["tsp_quality"] = (avg_nn, worst_nn, avg_2)

    ks = [5, 10, 20, 40, 80, 160]
    g = random_connected_graph(400, 800, seed=5)
    rows, ser = [], {"Dijkstra x k (build matrix)": [], "Nearest neighbour": [], "NN + 2-opt": []}
    for k in ks:
        stops = [0] + random.Random(k).sample(range(1, 400), k - 1)
        m, _ = stop_distance_matrix(g, stops)
        t = [timeit(lambda: stop_distance_matrix(g, stops), 1),
             timeit(lambda: nearest_neighbour(m, 0, stops)),
             timeit(lambda: two_opt(m, nearest_neighbour(m, 0, stops)), 1)]
        for kk, x in zip(ser, t): ser[kk].append(x)
        nn = tour_length(m, nearest_neighbour(m, 0, stops))
        t2 = tour_length(m, two_opt(m, nearest_neighbour(m, 0, stops)))
        rows.append([k, *[round(x, 3) for x in t], nn, t2])
        print("tsp", k, [round(x, 2) for x in t], "NN", nn, "2opt", t2)
    save_csv("runtime_route", ["stops", "dijkstra_matrix_ms", "nn_ms", "nn_2opt_ms", "nn_len", "2opt_len"], rows)
    chart("chart_route", "Route planning: runtime vs number of stops",
          "Number of stops (k)", ks, ser, log=True)

    # ---- 5. Whole pipeline on the three datasets -------------------------
    from courier.planner import load_dataset
    rows, steps = [], ["sort", "knapsack", "dijkstra", "tsp"]
    series = {s: [] for s in steps}
    names = ["sample_small", "sample_medium", "sample_large"]
    for nm in names:
        gr, ps, depot, cp = load_dataset(f"data/{nm}.json")
        res = plan(gr, ps, depot, cp)
        for s in steps: series[s].append(res["timings"][s] * 1000)
        rows.append([nm, len(ps), gr.n, len(res["chosen"]), len(res["stops"]) - 1,
                     res["length"], *[round(res["timings"][s] * 1000, 3) for s in steps]])
        print("pipeline", nm, rows[-1])
    save_csv("runtime_pipeline", ["dataset", "parcels", "nodes", "loaded", "stops", "route_km",
                                  *[s + "_ms" for s in steps]], rows)
    plt.figure(figsize=(6.5, 4.2))
    bottom = [0] * len(names)
    for s in steps:
        plt.bar(names, series[s], bottom=bottom, label=s)
        bottom = [b + v for b, v in zip(bottom, series[s])]
    plt.title("Full pipeline: time per step on each dataset"); plt.ylabel("Time (ms)")
    plt.legend(); plt.tight_layout(); plt.savefig("outputs/chart_pipeline.png", dpi=150); plt.close()
    print("done")


if __name__ == "__main__":
    main()
