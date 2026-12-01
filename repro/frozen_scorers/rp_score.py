"""Exp RP scorer (designs/expRP_evolved_credit_window.md). Frozen with the design; hashed before any run is queued.
  python rp_score.py --pilot   -> runs/rp_pilot_score.json  (premise check: HAND vs WIDE toxic-bite rate, tags _rpp0/1)
  python rp_score.py           -> runs/rp_score.json        (RP-0..RP-6 on tags _rp2.._rp21)
Readouts (per run, one world):
- c_end, w_end: mean of the logged population means wc / ww over the LAST 5 REGULAR log rows (t % 200 == 0; the extra
  row written when a run stops is excluded).
- tox: toxic-bite rate, measured as illness onsets per agent-step (every toxic bite causes exactly one onset, after the
  delay): the mean of the logged `ill` column over the regular log rows whose 200-step window starts at or after the
  first regular row with mean generation >= (generation reached - 5). (diag.csv's bite*_tox counters are not used: in
  cost-at-bite mode a toxic bite does not raise in_plant, so diag under-counts them.)
- Survival: a run survives if it finished and ends with n >= 50 (paper 1's exclusion rule). A tag enters a contrast only
  if every run in it survives; survivor counts are readouts in their own right.
Statistics: per-tag values, mean with a 95% percentile bootstrap over tags (10,000 resamples, seed 0); paired by tag.
"""
import csv
import json
import os
import sys

import numpy as np

D = os.environ.get("RP_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs", "j2live")  # RP_DIR: smoke tests only


def done(r):
    p = os.path.join(D, r, "config.json")
    return os.path.exists(p) and "minutes" in open(p).read()


def lrows(r):
    return list(csv.DictReader(open(os.path.join(D, r, "log.csv"))))


def regular(r):
    return [x for x in lrows(r) if int(x["t"]) % 200 == 0 and x["gen"] != ""]


def n_end(r):
    return int(lrows(r)[-1]["n"])


def win_end(r, k):
    R = [x for x in regular(r) if x.get(k, "") != ""][-5:]
    return float(np.mean([float(x[k]) for x in R])) if R else float("nan")


def tox(r):
    R = regular(r)
    g_end = float(lrows(r)[-1]["gen"] or R[-1]["gen"])
    t_from = next(int(x["t"]) for x in R if float(x["gen"]) >= g_end - 5)
    v = [float(x["ill"]) for x in R if int(x["t"]) - 200 >= t_from and x.get("ill", "") != ""]
    return float(np.mean(v)) if v else float("nan")


def boot(d, B=10000, seed=0):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    if len(d) == 0:
        return [float("nan")] * 3
    m = d[np.random.default_rng(seed).integers(0, len(d), (B, len(d)))].mean(1)
    return [round(float(d.mean()), 4), round(float(np.percentile(m, 2.5)), 4), round(float(np.percentile(m, 97.5)), 4)]


def tags_ok(arms, tags):
    return [k for k in tags if all(done(f"{a}{k}") for a in arms) and all(n_end(f"{a}{k}") >= 50 for a in arms)]


def pilot():
    S = {}
    for k in ("_rpp0", "_rpp1"):
        h, w = f"rpHANDdM{k}", f"rpWIDEdM{k}"
        if not (done(h) and done(w)):
            S[k] = "not finished"
            continue
        th, tw = tox(h), tox(w)
        S[k] = dict(tox_HAND=round(th, 5), tox_WIDE=round(tw, 5),
                    ratio_HAND_over_WIDE=round(th / tw, 3) if tw > 0 else float("nan"), n_end=[n_end(h), n_end(w)])
    ok = all(isinstance(v, dict) and v["ratio_HAND_over_WIDE"] <= 0.9 for v in S.values())  # nan -> fails
    S["premise_pass (HAND/WIDE <= 0.9 in both seeds)"] = ok
    return S, "rp_pilot_score.json"


def main_score():
    T = [f"_rp{k}" for k in range(2, 22)]  # _rp0/_rp1 were used by the first-design smoke (prereg section 5)
    S = {}
    ARMS = ("HAND", "WIDE", "EVO", "EVOfar", "EVOshuf")
    for d in ("S", "M"):  # survival readouts (pre-registered for every arm) and per-arm descriptives over survivors
        for arm in ARMS:
            S[f"survivors_{arm}[{d}]"] = f"{len(tags_ok((f'rp{arm}d{d}',), T))}/{sum(done(f'rp{arm}d{d}{k}') for k in T)}"
            kk = tags_ok((f"rp{arm}d{d}",), T)
            S[f"tox_{arm}[{d}]"] = boot([tox(f"rp{arm}d{d}{k}") for k in kk])
            if arm != "HAND":
                S[f"c_end_{arm}[{d}]"] = boot([win_end(f"rp{arm}d{d}{k}", "wc") for k in kk])
                S[f"w_end_{arm}[{d}]"] = boot([win_end(f"rp{arm}d{d}{k}", "ww") for k in kk])
    nsurv = lambda arm, d: len(tags_ok((f"rp{arm}d{d}",), T))
    ks = tags_ok(("rpEVOdS", "rpEVOdM"), T)  # RP-1: the window tracks the delay (paired by tag, both surviving)
    d1 = [win_end(f"rpEVOdM{k}", "wc") - win_end(f"rpEVOdS{k}", "wc") for k in ks]
    S["RP-1_c_end_EVO_M-S"] = boot(d1)
    S["n_RP-1"] = len(ks)
    S["RP-2_c_end_EVO[M]_CI_includes_7.5"] = S["c_end_EVO[M]"][1] <= 7.5 <= S["c_end_EVO[M]"][2]
    ks3 = tags_ok(("rpEVOshufdS", "rpEVOshufdM"), T)  # RP-3: drift null over tags surviving at both delays
    d3 = [win_end(f"rpEVOshufdM{k}", "wc") - win_end(f"rpEVOshufdS{k}", "wc") for k in ks3]
    S["n_RP-3 (scorable if >= 10)"] = len(ks3)
    S["RP-3_c_end_EVOshuf_M-S"] = boot(d3)
    S["RP-3_abs_mean_EVO_vs_EVOshuf"] = [round(abs(float(np.mean(d1))), 4) if d1 else float("nan"),
                                         round(abs(float(np.mean(d3))), 4) if d3 else float("nan")]
    ks4 = tags_ok(("rpHANDdM", "rpEVOdM"), T)  # RP-4: EVO / HAND illness rate at M (ratio of means, paired tags)
    H = np.array([tox(f"rpHANDdM{k}") for k in ks4])
    E = np.array([tox(f"rpEVOdM{k}") for k in ks4])
    if len(ks4):
        ix = np.random.default_rng(0).integers(0, len(ks4), (10000, len(ks4)))
        rb = E[ix].mean(1) / H[ix].mean(1)
        S["RP-4_tox_EVO/HAND[M]"] = [round(float(E.mean() / H.mean()), 4), round(float(np.percentile(rb, 2.5)), 4),
                                     round(float(np.percentile(rb, 97.5)), 4)]
    else:
        S["RP-4_tox_EVO/HAND[M]"] = [float("nan")] * 3
    S["n_RP-4"] = len(ks4)
    d5 = [win_end(f"rpEVOdM{k}", "ww") - win_end(f"rpEVOdS{k}", "ww") for k in ks]  # RP-5: wider window at M
    S["RP-5_w_end_EVO_M-S"] = boot(d5)
    S["RP-6a_survivors_EVOfar_vs_EVO[M]"] = [nsurv("EVOfar", "M"), nsurv("EVO", "M")]
    S["RP-6b_c_end_EVOfar[M] (scorable if >= 10 survivors)"] = S["c_end_EVOfar[M]"]
    S["verdicts"] = {
        "RP-0": nsurv("HAND", "S") >= 18 and nsurv("HAND", "M") >= 18,
        "RP-W": nsurv("WIDE", "S") <= 2 and nsurv("WIDE", "M") <= 2,
        "RP-1": S["RP-1_c_end_EVO_M-S"][1] > 0,
        "RP-2": bool(S["RP-2_c_end_EVO[M]_CI_includes_7.5"]),
        "RP-3": ("unscorable" if len(ks3) < 10 else
                 bool((S["RP-3_c_end_EVOshuf_M-S"][1] <= 0 <= S["RP-3_c_end_EVOshuf_M-S"][2])
                      and S["RP-3_abs_mean_EVO_vs_EVOshuf"][1] < S["RP-3_abs_mean_EVO_vs_EVOshuf"][0])),
        "RP-4": S["RP-4_tox_EVO/HAND[M]"][0] <= 1.2 and S["RP-4_tox_EVO/HAND[M]"][2] < 1.5,
        "RP-5": S["RP-5_w_end_EVO_M-S"][1] > 0,
        "RP-6a": nsurv("EVOfar", "M") < nsurv("EVO", "M"),
        "RP-6b": "unscorable" if nsurv("EVOfar", "M") < 10 else S["c_end_EVOfar[M]"][2] < 12,
    }
    return S, "rp_score.json"


if __name__ == "__main__":
    S, fn = pilot() if "--pilot" in sys.argv else main_score()
    for k, v in S.items():
        print(k, v)
    json.dump(S, open(os.path.join(os.path.dirname(D), fn), "w"), indent=1)
