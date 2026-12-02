"""Mini-Courier web UI - tiny stdlib HTTP server (no extra packages needed).

Usage:  python server.py [--port 8000]   then open http://localhost:8000
"""
import argparse
import glob
import json
import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from courier.graph import Graph
from courier.models import Parcel
from courier.planner import plan

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
STATIC_DIR = os.path.join(ROOT, "static")


def list_datasets():
    return sorted(os.path.splitext(os.path.basename(p))[0]
                  for p in glob.glob(os.path.join(DATA_DIR, "*.json")))


def read_dataset(name):
    # basename() blocks path traversal
    path = os.path.join(DATA_DIR, os.path.basename(name) + ".json")
    with open(path) as f:
        return json.load(f)


def parcel_json(p):
    return {"id": p.id, "dest": p.dest, "weight": p.weight,
            "priority": p.priority, "deadline": p.deadline, "value": p.value}


def run_plan(body):
    d = body.get("data") or read_dataset(body["dataset"])
    graph = Graph.from_edges(d["nodes"], d["edges"])
    parcels = [Parcel(**p) for p in d["parcels"]]
    cap = int(body.get("capacity") or d["capacity"])
    r = plan(graph, parcels, d["depot"], cap, keep_table=True,
             use_two_opt=bool(body.get("two_opt")))
    used = sum(p.weight for p in r["chosen"])
    chosen_ids = {p.id for p in r["chosen"]}
    small = len(r["stops"]) <= 12
    length = r["length"]
    return {
        "nodes": d["nodes"], "depot": d["depot"], "capacity": cap,
        "edges": d["edges"],
        "ordered": [dict(parcel_json(p), loaded=p.id in chosen_ids) for p in r["ordered"]],
        "best_value": r["best_value"], "weight_used": used,
        "stops": r["stops"], "tour": r["tour"], "full_route": r["full_route"],
        "length": None if math.isinf(length) else length,
        "nn_length": None if math.isinf(r["nn_length"]) else r["nn_length"],
        "two_opt": bool(body.get("two_opt")),
        "matrix": ([[None if math.isinf(r["matrix"][s][t]) else r["matrix"][s][t]
                     for t in r["stops"]] for s in r["stops"]] if small else None),
        "timings_ms": {k: v * 1000 for k, v in r["timings"].items()},
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload, ctype="application/json"):
        raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            with open(os.path.join(STATIC_DIR, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if path == "/api/datasets":
            return self._send(200, list_datasets())
        if path.startswith("/api/dataset/"):
            try:
                return self._send(200, read_dataset(path.rsplit("/", 1)[1]))
            except FileNotFoundError:
                return self._send(404, {"error": "dataset not found"})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/plan":
            return self._send(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
            self._send(200, run_plan(body))
        except FileNotFoundError:
            self._send(404, {"error": "dataset not found"})
        except Exception as e:  # bad input -> readable message in the UI
            self._send(400, {"error": f"{type(e).__name__}: {e}"})

    def log_message(self, fmt, *args):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args()
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"Mini-Courier UI running at http://{a.host}:{a.port}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
