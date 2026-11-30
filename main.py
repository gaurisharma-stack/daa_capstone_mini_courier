"""Mini-Courier Planner - run the full pipeline and print an execution trace.

Usage:  python main.py [--data data/sample_small.json] [--capacity N] [--two-opt]
"""
import argparse
from courier.planner import load_dataset, plan
from courier.models import Parcel


def show(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/sample_small.json")
    ap.add_argument("--capacity", type=int, help="override van capacity (kg)")
    ap.add_argument("--two-opt", action="store_true", help="improve tour with 2-opt")
    ap.add_argument("--show-table", action="store_true", help="print the DP table")
    a = ap.parse_args()

    graph, parcels, depot, cap = load_dataset(a.data)
    cap = a.capacity or cap
    print(f"Dataset: {a.data} | {graph.n} nodes, {len(graph.edges())} roads, "
          f"{len(parcels)} parcels, van capacity {cap} kg, depot = node {depot}")
    r = plan(graph, parcels, depot, cap, keep_table=True, use_two_opt=a.two_opt)

    show("PHASE 2a: Parcels sorted by deadline, then priority (merge sort)")
    print(f"{'#':>3} {'ID':<6}{'Dest':>5}{'Kg':>4}{'Prio':>5}{'Due(h)':>7}{'Value':>6}")
    for i, p in enumerate(r["ordered"][:25], 1):
        print(f"{i:>3} {p.id:<6}{p.dest:>5}{p.weight:>4}{p.priority:>5}{p.deadline:>7}{p.value:>6}")
    if len(r["ordered"]) > 25:
        print(f"    ... ({len(r['ordered']) - 25} more)")

    show("PHASE 2b: Box filling - 0/1 knapsack (dynamic programming)")
    used = sum(p.weight for p in r["chosen"])
    print(f"Best total value = {r['best_value']}   weight used = {used}/{cap} kg   "
          f"parcels loaded = {len(r['chosen'])}/{len(parcels)}")
    for p in r["chosen"][:25]:
        print(f"  load {p.id}  dest={p.dest:<4} {p.weight:>2} kg  value={p.value}")
    if len(r["chosen"]) > 25:
        print(f"  ... ({len(r['chosen']) - 25} more)")
    if a.show_table and len(parcels) <= 15:
        print("\nDP table (rows = first i parcels, columns = capacity 0..cap):")
        for i, row in enumerate(r["table"]):
            print(f"i={i:>2} " + " ".join(f"{v:>3}" for v in row))

    show("PHASE 3: Route - Dijkstra distances + nearest-neighbour TSP")
    print("Stops (depot + delivery points):", r["stops"])
    if len(r["stops"]) <= 12:
        print("\nShortest-path distance matrix (Dijkstra):")
        print("      " + "".join(f"{s:>5}" for s in r["stops"]))
        for s in r["stops"]:
            print(f"{s:>5} " + "".join(f"{r['matrix'][s][t]:>5}" for t in r["stops"]))
    print("\nDelivery order :", " -> ".join(map(str, r["tour"])))
    print("Full road path :", " -> ".join(map(str, r["full_route"][:60])),
          "..." if len(r["full_route"]) > 60 else "")
    print(f"Route length   : {r['length']} km"
          + (f"  (nearest-neighbour was {r['nn_length']}, improved by 2-opt)" if a.two_opt else ""))

    show("RUNTIME OF MAJOR STEPS")
    for k, v in r["timings"].items():
        print(f"  {k:<10}: {v * 1000:10.3f} ms")


if __name__ == "__main__":
    main()
