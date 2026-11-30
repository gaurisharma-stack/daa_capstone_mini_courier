"""Phase 3a - Weighted road graph and Dijkstra's shortest-path algorithm."""
import heapq
import random

INF = float("inf")


class Graph:
    """Undirected weighted graph stored as an adjacency list.

    Nodes are 0..n-1. Node 0 is normally the depot (warehouse).
    """

    def __init__(self, n):
        self.n = n
        self.adj = [[] for _ in range(n)]   # adj[u] = [(v, weight), ...]

    def add_edge(self, u, v, w):
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))

    @classmethod
    def from_edges(cls, n, edges):
        g = cls(n)
        for u, v, w in edges:
            g.add_edge(u, v, w)
        return g

    def edges(self):
        return [(u, v, w) for u in range(self.n) for v, w in self.adj[u] if u < v]

    # ------------------------------------------------------------------
    def dijkstra(self, src):
        """Binary-heap Dijkstra. O((V + E) log V). Non-negative weights only.

        Returns (dist, prev); prev[] lets us rebuild the actual path.
        """
        dist = [INF] * self.n
        prev = [-1] * self.n
        dist[src] = 0
        heap = [(0, src)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:          # stale entry, skip
                continue
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    def dijkstra_array(self, src):
        """Simple O(V^2) Dijkstra (linear scan for min). Used for comparison."""
        dist = [INF] * self.n
        prev = [-1] * self.n
        done = [False] * self.n
        dist[src] = 0
        for _ in range(self.n):
            u, best = -1, INF
            for i in range(self.n):
                if not done[i] and dist[i] < best:
                    u, best = i, dist[i]
            if u == -1:
                break
            done[u] = True
            for v, w in self.adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    prev[v] = u
        return dist, prev


def build_path(prev, src, dst):
    """Rebuild src -> dst node list from a prev[] array."""
    path, cur = [], dst
    while cur != -1:
        path.append(cur)
        if cur == src:
            break
        cur = prev[cur]
    path.reverse()
    return path if path and path[0] == src else []


def random_connected_graph(n, extra_edges, seed=0, max_w=20):
    """Random connected graph: a random spanning tree + `extra_edges` more edges."""
    rng = random.Random(seed)
    g = Graph(n)
    seen = {}
    nodes = list(range(n))
    rng.shuffle(nodes)
    for i in range(1, n):                      # spanning tree => connected
        u, v = nodes[i], nodes[rng.randrange(i)]
        w = rng.randint(1, max_w)
        g.add_edge(u, v, w); seen[(min(u, v), max(u, v))] = 1
    added = 0
    while added < extra_edges:
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v and (min(u, v), max(u, v)) not in seen:
            g.add_edge(u, v, rng.randint(1, max_w))
            seen[(min(u, v), max(u, v))] = 1
            added += 1
    return g
