"""Train the headline stacking model once and save it for the live demo.

Same pipeline, config and seed as the headline run
(scripts/run_models.py --task stacking). Fitted on the training file only.
After fitting it scores the full test file and checks the metrics against
the saved headline run; the saved model is used by scripts/live_demo.py only
if they are identical (the demo refuses to start otherwise).

Writes:
  models/stacking_seed<seed>.joblib   (ignored by git: built from the data)
  models/stacking_seed<seed>.json     (model sha256 + check result, read by the demo)
  results/runs/<date>_live_model_seed<seed>/  metrics.csv + run_meta.json

Usage:
  .venv/bin/python scripts/train_and_save.py [--config configs/run.toml]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DEFAULT_CONFIG, REPO_ROOT, RunRecord, binary_metrics, check_features,  # noqa: E402
                    data_paths, load_config, load_train_test, new_run_dir, sha256_file)
from models import stacking_pipeline  # noqa: E402

REFERENCE = REPO_ROOT / "results" / "runs" / "2026-11-15_stacking_binary_seed42" / "metrics.csv"
METRIC_COLS = ["TP", "TN", "FN", "FP", "accuracy", "precision", "recall", "f1", "far", "auc"]
MODEL_DIR = REPO_ROOT / "models"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    p.add_argument("--reference", type=Path, default=REFERENCE)
    a = p.parse_args()

    cfg = load_config(a.config)
    seed = cfg["seed"]
    out = new_run_dir(cfg, "runs", f"live_model_seed{seed}")
    rec = RunRecord("scripts/train_and_save.py", cfg, a.config, out, list(data_paths(cfg)))

    tr, te = load_train_test(cfg)
    feats = cfg["features"]["names"]
    check_features(tr, feats)
    check_features(te, feats)
    ycol = cfg["data"]["label_col"]

    model = stacking_pipeline(cfg, seed)
    t = time.time()
    model.fit(tr[feats], tr[ycol].to_numpy())
    fit_s = time.time() - t
    print(f"fit {fit_s:.1f} s", flush=True)

    y_te = te[ycol].to_numpy()
    pred = model.predict(te[feats])
    score = model.decision_function(te[feats])
    m = binary_metrics(y_te, pred, score)
    row = {"model": "stacking", "subset": "test_all", "rows": len(te), **m, "fit_seconds": round(fit_s, 1)}
    pd.DataFrame([row]).to_csv(out / "metrics.csv", index=False)

    new = pd.DataFrame([row])[METRIC_COLS].round(6)
    ref = pd.read_csv(a.reference)
    ref = ref[ref["subset"] == "test_all"][METRIC_COLS].round(6).reset_index(drop=True)
    identical = bool(new.equals(ref))

    MODEL_DIR.mkdir(exist_ok=True)
    model_path = MODEL_DIR / f"stacking_seed{seed}.joblib"
    joblib.dump(model, model_path, compress=3)
    info = {
        "model_file": str(model_path.relative_to(REPO_ROOT)),
        "model_sha256": sha256_file(model_path),
        "seed": seed,
        "features": feats,
        "run_dir": str(out.relative_to(REPO_ROOT)),
        "reference": str(Path(a.reference).resolve().relative_to(REPO_ROOT)),
        "identical_to_reference": identical,
        "test_metrics": {k: (float(v) if isinstance(v, (float, np.floating)) else int(v)) for k, v in m.items()},
    }
    (MODEL_DIR / f"stacking_seed{seed}.json").write_text(json.dumps(info, indent=2))
    rec.save(model_file=info["model_file"], model_sha256=info["model_sha256"],
             identical_to_reference=identical, reference=info["reference"])

    print(f"accuracy {m['accuracy']:.4f}  FAR {m['far']:.4f}  TP {m['TP']} TN {m['TN']} FN {m['FN']} FP {m['FP']}")
    print("RESULT:", "IDENTICAL to the saved headline run" if identical else "DIFFERENT from the saved headline run")
    print(f"saved {model_path.relative_to(REPO_ROOT)} and run folder {out.relative_to(REPO_ROOT)}")
    return 0 if identical else 1


if __name__ == "__main__":
    raise SystemExit(main())
