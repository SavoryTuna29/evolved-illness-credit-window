"""Exp RP, EXPLORATORY (lead, 12-01; not preregistered, no new runs): why do evolved (EVO) windows have less illness
than HAND? Existing main-block logs only (tags _rp2.._rp21, EVO vs HAND, delays S and M, paired by tag).

Window: the last 5 generations, the same rows rp_score.tox() uses, except that rows are kept when their 200-step
interval ENDS inside the window (t >= t_from). This avoids the empty window in rpHANDdM_rp16, and is used for every run.
  (a) Intake: encounters, good bites and toxic bites per agent-step (toxic bites = illness onsets, `ill` in log.csv,
      one onset per toxic bite; diag's bite*_tox counter is blind in cost-at-bite mode).
      P(bite | good encounter), P(bite | toxic encounter), toxic share of bites.
  (b) Population: mean n over the window (the world area is fixed, so n is density up to a constant).
  (c) Delay structure: analytic (sim2.py draws each toxic bite's onset delay from randint(lo, hi + 1), uniform), plus
      which buffer slots each evolved window covers.
  python rp_explore.py  -> runs/rp_explore.json
"""
import csv
import json
import os

import numpy as np

import rp_score as r

T = [f"_rp{k}" for k in range(2, 22)]


def window_rows(run):
    R = r.regular(run)
    g_end = float(r.lrows(run)[-1]["gen"] or R[-1]["gen"])
    t_from = next(int(x["t"]) for x in R if float(x["gen"]) >= g_end - 5)
    return [x for x in R if int(x["t"]) >= t_from], t_from


def stats(run):
    L, t_from = window_rows(run)
    ill = {int(x["t"]): float(x["ill"]) for x in L}
    n = np.mean([float(x["n"]) for x in L])
    D = [x for x in csv.DictReader(open(os.path.join(r.D, run, "diag.csv"))) if x["grp"] == "pos" and int(x["t1"]) in ill]
    st = sum(int(x["n_agent_steps"]) for x in D)
    eg = sum(int(x["enc0_good"]) + int(x["enc1_good"]) for x in D)
    et = sum(int(x["enc0_tox"]) + int(x["enc1_tox"]) for x in D)
    bg = sum(int(x["bite0_good"]) + int(x["bite1_good"]) for x in D)
    bt = sum(ill[int(x["t1"])] * int(x["n_agent_steps"]) for x in D)  # toxic bites = onsets
    return dict(n=n, enc_good=eg / st, enc_tox=et / st, bite_good=bg / st, bite_tox=bt / st, bites=(bg + bt) / st,
                p_bite_good=bg / eg, p_bite_tox=bt / et, tox_share=bt / (bg + bt), rows=len(D))


def boot(d, seed=0):
    d = np.asarray(d, float)
    m = d[np.random.default_rng(seed).integers(0, len(d), (10000, len(d)))].mean(1)
    return [round(float(d.mean()), 4), round(float(np.percentile(m, 2.5)), 4), round(float(np.percentile(m, 97.5)), 4)]


out = {}
for dl in "SM":
    H = [stats(f"rpHANDd{dl}{k}") for k in T]
    E = [stats(f"rpEVOd{dl}{k}") for k in T]
    for key in H[0]:
        if key == "rows":
            continue
        h = np.array([x[key] for x in H])
        e = np.array([x[key] for x in E])
        out[f"{dl}:{key}"] = dict(HAND=round(float(h.mean()), 5), EVO=round(float(e.mean()), 5),
                                  ratio_EVO_HAND=boot(e / h))
    out[f"{dl}:min_rows"] = min(x["rows"] for x in H + E)

# (c) slot coverage of the mean evolved window vs the causal delay slots (index i = bite seen at delay i)
S = json.load(open(os.path.join(r.D, "..", "rp_score.json")))
for dl, (lo, hi) in (("S", (1, 3)), ("M", (5, 10))):
    c, w = S[f"c_end_EVO[{dl}]"][0], S[f"w_end_EVO[{dl}]"][0]
    cov = [i for i in range(21) if abs(i - c) <= w]
    causal = list(range(lo, hi + 1))
    out[f"{dl}:window_slots"] = dict(evolved=cov, causal=causal, causal_covered=[i for i in cov if i in causal],
                                     noncausal_covered=[i for i in cov if i not in causal],
                                     share_of_onsets_creditable=round(len([i for i in cov if i in causal]) / len(causal), 3))
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(r.D, "..", "rp_explore.json"), "w"), indent=1)
