# Mini-Courier Planner (DAA Capstone, ETCCDA302)

Given parcels and delivery points, the program sorts parcels by urgency, picks the
best set for one van trip (0/1 knapsack DP), and plans the delivery route
(Dijkstra + nearest-neighbour TSP, optional 2-opt).

## Folder layout
| Path | Purpose |
|---|---|
| `courier/` | `models.py` (Parcel), `sorting.py`, `knapsack.py`, `graph.py` (Dijkstra), `tsp.py`, `planner.py` (pipeline) |
| `main.py` | Run the full pipeline and print the trace |
| `benchmark.py` | Phase 4 runtime experiments -> `outputs/*.csv`, `outputs/chart_*.png` |
| `generate_datasets.py` | Recreates `data/sample_small/medium/large.json` (fixed seeds) |
| `tests/test_all.py` | 10 correctness tests |
| `REPORT.md` / `REPORT.docx` | Design, results, analysis |
| `outputs/` | Screenshots, charts, CSVs, logs |

## How to run (Python 3.8+, no packages needed except matplotlib for charts)
```
python generate_datasets.py                 # optional, datasets already included
python main.py                              # small dataset, prints everything
python main.py --show-table                 # also prints the DP table
python main.py --data data/sample_large.json --two-opt
python main.py --capacity 20                # change van capacity
python -m unittest discover -s tests -v     # tests
python benchmark.py                         # charts (needs matplotlib)
```
Custom input: JSON with `nodes`, `depot`, `capacity`, `edges` ([u,v,km]) and
`parcels` (id, dest, weight, priority 1-5, deadline in hours).
