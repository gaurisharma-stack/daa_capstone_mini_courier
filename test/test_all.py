"""Correctness evidence (Phase 4). Run:  python -m unittest discover -s tests -v"""
import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from courier.models import Parcel
from courier.sorting import merge_sort, quick_sort, insertion_sort
from courier.knapsack import knapsack_dp, knapsack_brute_force, knapsack_value_only
from courier.graph import Graph, build_path, random_connected_graph
from courier.tsp import (stop_distance_matrix, nearest_neighbour, tour_length,
                         brute_force_tsp, two_opt)
from courier.planner import load_dataset, plan

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


class TestSorting(unittest.TestCase):
    def test_matches_python_sorted(self):
        rng = random.Random(1)
        for n in (0, 1, 2, 10, 200):
            a = [rng.randint(0, 30) for _ in range(n)]
            for f in (merge_sort, quick_sort, insertion_sort):
                self.assertEqual(f(a), sorted(a), f.__name__)

    def test_merge_sort_is_stable(self):
        pairs = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
        self.assertEqual(merge_sort(pairs, key=lambda x: x[0]),
                         [(1, "b"), (1, "d"), (2, "a"), (2, "c")])

    def test_parcel_order(self):
        ps = [Parcel("A", 1, 1, 1, 5), Parcel("B", 1, 1, 5, 5), Parcel("C", 1, 1, 1, 2)]
        self.assertEqual([p.id for p in merge_sort(ps, Parcel.sort_key)], ["C", "B", "A"])


class TestKnapsack(unittest.TestCase):
    def test_textbook_case(self):
        best, chosen, _ = knapsack_dp([1, 3, 4, 5], [1, 4, 5, 7], 7)
        self.assertEqual(best, 9)                      # items of weight 3 + 4
        self.assertEqual(sorted(chosen), [1, 2])

    def test_matches_brute_force(self):
        rng = random.Random(3)
        for _ in range(50):
            n = rng.randint(1, 10)
            w = [rng.randint(1, 10) for _ in range(n)]
            v = [rng.randint(1, 30) for _ in range(n)]
            c = rng.randint(1, 30)
            best, chosen, _ = knapsack_dp(w, v, c)
            self.assertEqual(best, knapsack_brute_force(w, v, c))
            self.assertEqual(best, knapsack_value_only(w, v, c))
            self.assertLessEqual(sum(w[i] for i in chosen), c)
            self.assertEqual(sum(v[i] for i in chosen), best)

    def test_nothing_fits(self):
        self.assertEqual(knapsack_dp([10], [5], 3)[:2], (0, []))


class TestGraph(unittest.TestCase):
    def test_dijkstra_known_graph(self):
        g = Graph.from_edges(5, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)])
        dist, prev = g.dijkstra(0)
        self.assertEqual(dist[:4], [0, 3, 1, 4])
        self.assertEqual(build_path(prev, 0, 3), [0, 2, 1, 3])
        self.assertEqual(dist[4], float("inf"))        # unreachable node

    def test_heap_equals_array_version(self):
        for s in range(5):
            g = random_connected_graph(60, 100, seed=s)
            self.assertEqual(g.dijkstra(0)[0], g.dijkstra_array(0)[0])


class TestRoute(unittest.TestCase):
    def test_nn_valid_and_near_optimal(self):
        for s in range(10):
            g = random_connected_graph(30, 40, seed=s)
            stops = [0] + random.Random(s).sample(range(1, 30), 6)
            m, _ = stop_distance_matrix(g, stops)
            tour = nearest_neighbour(m, 0, stops)
            self.assertEqual(tour[0], 0); self.assertEqual(tour[-1], 0)
            self.assertEqual(sorted(tour[:-1]), sorted(stops))     # each stop once
            opt, _ = brute_force_tsp(m, 0, stops)
            self.assertGreaterEqual(tour_length(m, tour), opt)     # never beats optimum
            self.assertLessEqual(tour_length(m, two_opt(m, tour)), tour_length(m, tour))


class TestPipeline(unittest.TestCase):
    def test_all_datasets(self):
        for name in ("sample_small", "sample_medium", "sample_large"):
            g, ps, depot, cap = load_dataset(os.path.join(DATA, name + ".json"))
            r = plan(g, ps, depot, cap)
            self.assertLessEqual(sum(p.weight for p in r["chosen"]), cap)
            self.assertEqual({p.dest for p in r["chosen"]} - {depot}, set(r["stops"]) - {depot})
            self.assertEqual(r["full_route"][0], depot); self.assertEqual(r["full_route"][-1], depot)
            # consecutive nodes in the expanded route must be real roads
            for a, b in zip(r["full_route"], r["full_route"][1:]):
                self.assertIn(b, [v for v, _ in g.adj[a]])


if __name__ == "__main__":
    unittest.main()
