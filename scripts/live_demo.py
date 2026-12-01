"""Live IDS demo: replay UNSW-NB15 test records through the saved stacking model.

Runs a small local web server (Python standard library only, no extra
packages) on http://127.0.0.1:8000. It only listens on this computer and
works offline. Build the model first:

  .venv/bin/python scripts/train_and_save.py
  .venv/bin/python scripts/live_demo.py [--port 8000] [--seed 42]

The demo refuses to start unless models/stacking_seed<seed>.json says the
saved model reproduced the headline run exactly, and the model file's
sha256 still matches. Records come from the official test file (never used
for fitting). Nothing is tuned or filtered to look better: "random" draws
uniformly from all 82,332 test records.

Endpoints:
  GET  /                 the demo page (demo/index.html)
  GET  /api/info         model check, measured and paper-reported metrics, feature list
  GET  /api/next?kind=   one test record + prediction; kind = random | attack | normal | sttl254_normal
  POST /api/predict      JSON {feature: value, ...} -> prediction (the "try your own" panel)
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DEFAULT_CONFIG, REPO_ROOT, data_paths, load_config, load_split, sha256_file  # noqa: E402

PAGE = REPO_ROOT / "demo" / "index.html"

# paper-reported: Rajagopal et al. (2020), Table 4, UNSW-NB15 binary, stacking
PAPER = {"accuracy": 0.94, "precision": 0.96, "recall": 0.93, "f1": 0.95, "far": 0.052,
         "source": "paper-reported, Rajagopal et al. (2020) Table 4"}

PLAIN = {
    "sbytes": "bytes sent by the source",
    "sttl": "time-to-live of the source's packets",
    "sload": "source bits per second",
    "tcprtt": "TCP handshake round-trip time (s)",
    "smean": "average packet size from the source",
    "ct_srv_src": "recent connections, same service + source",
    "ct_state_ttl": "connection state / TTL pattern code",
    "ct_src_dport_ltm": "recent connections, same source + destination port",
    "ct_dst_src_ltm": "recent connections, same source + destination",
    "ct_srv_dst": "recent connections, same service + destination",
    "service": "application protocol ('-' = none)",
}


class Demo:
    def __init__(self, cfg: dict, seed: int):
        self.cfg = cfg
        self.feats = cfg["features"]["names"]
        self.cat = cfg["features"]["categorical"]
        info_path = REPO_ROOT / "models" / f"stacking_seed{cfg['seed']}.json"
        if not info_path.exists():
            raise SystemExit("No saved model. Run: .venv/bin/python scripts/train_and_save.py")
        self.info = json.loads(info_path.read_text())
        model_path = REPO_ROOT / self.info["model_file"]
        if not self.info.get("identical_to_reference"):
            raise SystemExit("STOP: the saved model did not reproduce the headline run; not starting the demo.")
        if sha256_file(model_path) != self.info["model_sha256"]:
            raise SystemExit("STOP: model file changed since it was checked; re-run train_and_save.py.")
        self.model = joblib.load(model_path)
        self.prep = self.model.named_steps["prep"]
        self.stack = self.model.named_steps["stack"]
        _, te_path = data_paths(cfg)
        te = load_split(te_path)
        self.test = te[self.feats + [cfg["data"]["label_col"], cfg["data"]["category_col"]]].reset_index(drop=True)
        self.label = cfg["data"]["label_col"]
        self.category = cfg["data"]["category_col"]
        self.services = sorted(self.test["service"].astype(str).unique().tolist())
        self.rng = np.random.default_rng(seed)
        self.lock = threading.Lock()
        y = self.test[self.label]
        self.pools = {
            "random": np.arange(len(self.test)),
            "attack": np.flatnonzero(y == 1),
            "normal": np.flatnonzero(y == 0),
            "sttl254_normal": np.flatnonzero((y == 0) & (self.test["sttl"] == 254)),
        }
        # median of each numeric feature in the test file, used to prefill "try your own"
        self.defaults = {f: (float(self.test[f].median()) if f not in self.cat else "-") for f in self.feats}

    def explain(self, X: pd.DataFrame) -> dict:
        Z = self.prep.transform(X)
        votes = {name: float(est.predict_proba(Z)[0, 1]) for name, est in self.stack.named_estimators_.items()}
        score = float(self.model.decision_function(X)[0])
        pred = int(self.model.predict(X)[0])
        return {"prediction": pred, "svm_score": score, "base_attack_prob": votes}

    def next_record(self, kind: str) -> dict:
        if kind not in self.pools:
            raise ValueError(f"unknown kind {kind!r}; use one of {sorted(self.pools)}")
        pool = self.pools[kind]
        with self.lock:
            i = int(self.rng.choice(pool))
        row = self.test.iloc[[i]]
        out = self.explain(row[self.feats])
        rec = row.iloc[0]
        out.update({
            "row": i + 1,  # 1-based row in the test file (after the header)
            "features": {f: (str(rec[f]) if f in self.cat else float(rec[f])) for f in self.feats},
            "truth": int(rec[self.label]),
            "attack_cat": str(rec[self.category]).strip(),
            "pool_size": int(len(pool)),
        })
        return out

    def predict_custom(self, values: dict) -> dict:
        row = {}
        for f in self.feats:
            v = values.get(f, self.defaults[f])
            row[f] = str(v) if f in self.cat else float(v)
        return self.explain(pd.DataFrame([row])[self.feats]) | {"features": row}

    def api_info(self) -> dict:
        return {
            "measured": self.info["test_metrics"] | {"source": f"measured ({self.info['run_dir']}/metrics.csv)"},
            "paper": PAPER,
            "check": {"identical_to_reference": self.info["identical_to_reference"],
                      "reference": self.info["reference"], "model_sha256": self.info["model_sha256"][:12]},
            "test_rows": int(len(self.test)),
            "pools": {k: int(len(v)) for k, v in self.pools.items()},
            "features": [{"name": f, "plain": PLAIN.get(f, f), "categorical": f in self.cat,
                          "default": self.defaults[f]} for f in self.feats],
            "services": self.services,
        }


def make_handler(demo: Demo):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj: dict, code: int = 200) -> None:
            self._send(code, json.dumps(obj).encode(), "application/json")

        def do_GET(self):  # noqa: N802
            u = urlparse(self.path)
            if u.path in ("/", "/index.html"):
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif u.path == "/api/info":
                self._json(demo.api_info())
            elif u.path == "/api/next":
                kind = parse_qs(u.query).get("kind", ["random"])[0]
                try:
                    self._json(demo.next_record(kind))
                except ValueError as exc:
                    self._json({"error": str(exc)}, 400)
            else:
                self._json({"error": "not found"}, 404)

        def do_POST(self):  # noqa: N802
            if urlparse(self.path).path != "/api/predict":
                return self._json({"error": "not found"}, 404)
            try:
                n = int(self.headers.get("Content-Length", 0))
                self._json(demo.predict_custom(json.loads(self.rfile.read(n) or b"{}")))
            except (ValueError, TypeError) as exc:
                self._json({"error": f"bad input: {exc}"}, 400)

        def log_message(self, fmt, *args):  # keep the terminal quiet during the talk
            pass

    return Handler


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--seed", type=int, default=None, help="seed for which test records are drawn (default: config seed)")
    a = p.parse_args()
    cfg = load_config(a.config)
    print("Loading model and test records...", flush=True)
    demo = Demo(cfg, a.seed if a.seed is not None else cfg["seed"])
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(demo))
    print(f"Live IDS demo ready: http://127.0.0.1:{a.port}   (Ctrl+C to stop)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
