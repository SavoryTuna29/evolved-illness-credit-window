"""Exp RP, RP-4 sensitivity check for the disclosed deviation (written after scoring, 12-01; not preregistered).
The frozen tox() is NaN for rpHANDdM_rp16. Instead of dropping that pair (rp_score_dev_rp4.py), impute its HAND value
as (a) the lowest HAND value among the other 19 tags, (b) 0 (an impossible worst case for EVO/HAND), and rerun RP-4
exactly as frozen (paired tags, ratio of means, 10,000 bootstrap draws, rng seed 0).
  python rp4_imputation_check.py   -> runs/rp4_imputation_check.json
"""
import json
import os

import numpy as np

import rp_score as r

T = [f"_rp{k}" for k in range(2, 22)]
ks = r.tags_ok(("rpHANDdM", "rpEVOdM"), T)
H = np.array([r.tox(f"rpHANDdM{k}") for k in ks])
E = np.array([r.tox(f"rpEVOdM{k}") for k in ks])
assert np.isnan(E).sum() == 0 and np.isnan(H).sum() == 1


def ratio(Hf):
    ix = np.random.default_rng(0).integers(0, len(ks), (10000, len(ks)))
    rb = E[ix].mean(1) / Hf[ix].mean(1)
    return [round(float(E.mean() / Hf.mean()), 4), round(float(np.percentile(rb, 2.5)), 4),
            round(float(np.percentile(rb, 97.5)), 4)]


S = {"imputed_tag": [k for k, h in zip(ks, H) if np.isnan(h)],
     "RP-4_impute_lowest_HAND": ratio(np.where(np.isnan(H), np.nanmin(H), H)),
     "RP-4_impute_zero": ratio(np.where(np.isnan(H), 0.0, H))}
print(json.dumps(S, indent=1))
json.dump(S, open(os.path.join(r.D, "..", "rp4_imputation_check.json"), "w"), indent=1)
