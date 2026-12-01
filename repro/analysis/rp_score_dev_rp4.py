"""Exp RP, DISCLOSED DEVIATION from the frozen scorer (rp_score.py, sha256 05d00907...), written after scoring (12-01).

Problem: the frozen tox() returns NaN when no 200-step logging interval lies wholly inside a run's last 5 generations.
In the main block this happens for one run only, rpHANDdM_rp16 (generations went from 94.4 to 100 within 375 steps).
Every other frozen statistic drops NaN (boot); RP-4's ratio-of-means does not, so the frozen RP-4 verdict is False
because of NaN, not because of the data.

This script recomputes RP-4 exactly as frozen (paired tags, ratio of means, 10,000 bootstrap draws, rng seed 0),
dropping the pair with a NaN tox. The frozen output in runs/rp_score.json is left unchanged.
  python rp_score_dev_rp4.py   -> runs/rp_score_dev_rp4.json
"""
import json
import os

import numpy as np

import rp_score as r

T = [f"_rp{k}" for k in range(2, 22)]
ks = r.tags_ok(("rpHANDdM", "rpEVOdM"), T)
nan = [k for k in ks if np.isnan(r.tox(f"rpHANDdM{k}")) or np.isnan(r.tox(f"rpEVOdM{k}"))]
ks = [k for k in ks if k not in nan]
H = np.array([r.tox(f"rpHANDdM{k}") for k in ks])
E = np.array([r.tox(f"rpEVOdM{k}") for k in ks])
ix = np.random.default_rng(0).integers(0, len(ks), (10000, len(ks)))
rb = E[ix].mean(1) / H[ix].mean(1)
est = [round(float(E.mean() / H.mean()), 4), round(float(np.percentile(rb, 2.5)), 4), round(float(np.percentile(rb, 97.5)), 4)]
S = {"dropped_tags_nan_tox": nan, "n": len(ks), "RP-4_tox_EVO/HAND[M]": est,
     "RP-4_dev_verdict": est[0] <= 1.2 and est[2] < 1.5}
print(json.dumps(S, indent=1))
json.dump(S, open(os.path.join(r.D, "..", "rp_score_dev_rp4.json"), "w"), indent=1)
