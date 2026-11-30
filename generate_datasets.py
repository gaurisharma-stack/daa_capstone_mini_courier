"""Create the sample datasets in data/ (reproducible - fixed seeds)."""
import json
import random
from courier.graph import random_connected_graph


def make(name, nodes, extra, n_parcels, capacity, seed):
    rng = random.Random(seed)
    g = random_connected_graph(nodes, extra, seed=seed)
    parcels = [dict(id=f"P{i+1:03d}", dest=rng.randrange(1, nodes),
                    weight=rng.randint(1, 15), priority=rng.randint(1, 5),
                    deadline=rng.randint(1, 24)) for i in range(n_parcels)]
    data = dict(name=name, nodes=nodes, depot=0, capacity=capacity,
                edges=g.edges(), parcels=parcels)
    with open(f"data/{name}.json", "w") as f:
        json.dump(data, f)
    print(f"wrote data/{name}.json  ({nodes} nodes, {len(g.edges())} edges, {n_parcels} parcels)")


if __name__ == "__main__":
    make("sample_small", 12, 10, 12, 30, seed=7)       # readable by hand
    make("sample_medium", 60, 90, 80, 120, seed=11)
    make("sample_large", 300, 600, 500, 400, seed=21)
