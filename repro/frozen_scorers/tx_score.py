"""Exp RP-TX scorer (designs/expRPTX_window_transplant.md). FROZEN with the prereg (sha256 in
designs/expRPTX_window_transplant.sha256) before any TX run.
  python tx_score.py           -> runs/tx_score.json
  python tx_score.py --gate    -> determinism gate only (HAND reruns vs main block)

Window: the last 5 generations of each run; a 200-step log row counts when its interval ENDS inside the window
(t >= t_from). This replaces rp_score.tox()'s "starts inside" rule, which returned NaN for rpHANDdM_rp16. It is applied
to every run, HAND included, so HAND values here differ slightly from the RP main-block table.
Pairs: tag k counts when both runs finished and both have n_end >= 50. A pair with any NaN statistic is dropped from
EVERY measure at that delay (one pair set per delay). A comparison with fewer than 15 pairs is unscorable.
Toxic intake is measured as ONSET-STEPS (agent-steps with illnow > 0, the learner's actual signal), not toxic bites:
two toxic bites coming due on the same step count once (red-team 12-01). Ratios are ratio-of-means over paired tags
(rp_explore.py used mean-of-ratios; the two are not identical). diag rows of both groups (neg + pos) are summed, matching
the world-level `ill` (in the RP main block the neg group has 0 agent-steps).
Primary: TX-1. TX-2..TX-7 are secondary, reported without multiple-comparison correction.
"""
import csv
import json
import os
import sys

import numpy as np

D = os.environ.get("TX_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs", "j2live")
T = [f"_rp{k}" for k in range(2, 22)]
GATE = [("rpHANDdM_rp2", "rpHANDdM_rp2_txrepro"), ("rpHANDdM_rp15", "rpHANDdM_rp15_txrepro"),
        ("rpHANDdS_rp2", "rpHANDdS_rp2_txrepro")]


def lrows(run):
    return list(csv.DictReader(open(os.path.join(D, run, "log.csv"))))


def done(run):
    try:
        return "minutes" in json.load(open(os.path.join(D, run, "config.json")))
    except Exception:
        return False


def n_end(run):
    return int(lrows(run)[-1]["n"])


def ok(run):
    return done(run) and n_end(run) >= 50


def stats(run):
    L = lrows(run)
    R = [x for x in L if int(x["t"]) % 200 == 0 and x["gen"] != ""]
    g_end = float(L[-1]["gen"] or R[-1]["gen"])
    t_from = next(int(x["t"]) for x in R if float(x["gen"]) >= g_end - 5)
    W = [x for x in R if int(x["t"]) >= t_from and x.get("ill", "") != ""]
    if not W:
        return None
    ill = {int(x["t"]): float(x["ill"]) for x in W}
    Dg = [x for x in csv.DictReader(open(os.path.join(D, run, "diag.csv"))) if int(x["t1"]) in ill]  # neg + pos
    st = sum(int(x["n_agent_steps"]) for x in Dg)
    if st == 0:
        return None
    eg = sum(int(x["enc0_good"]) + int(x["enc1_good"]) for x in Dg)
    et = sum(int(x["enc0_tox"]) + int(x["enc1_tox"]) for x in Dg)
    bg = sum(int(x["bite0_good"]) + int(x["bite1_good"]) for x in Dg)
    bt = sum(ill[int(x["t1"])] * int(x["n_agent_steps"]) for x in Dg)  # onset-steps (see docstring)
    nan = float("nan")
    return dict(ill=bt / st, tox_share=bt / (bg + bt) if bg + bt else nan,
                sel=(bt / et) / (bg / eg) if et and eg and bg else nan,  # P(onset | toxic enc) / P(bite | good enc)
                enc_tox=et / st, enc_good=eg / st,
                n=float(np.mean([float(x["n"]) for x in W])), bites=(bg + bt) / st)


def boot_ratio(num, den, seed=0):
    """paired tags; ratio of means with a 10,000-draw bootstrap over tags"""
    num, den = np.asarray(num, float), np.asarray(den, float)
    keep = ~(np.isnan(num) | np.isnan(den))
    num, den = num[keep], den[keep]
    if len(num) < 15:
        return [float("nan")] * 3, int(len(num))
    ix = np.random.default_rng(seed).integers(0, len(num), (10000, len(num)))
    rb = num[ix].mean(1) / den[ix].mean(1)
    return [round(float(num.mean() / den.mean()), 4), round(float(np.percentile(rb, 2.5)), 4),
            round(float(np.percentile(rb, 97.5)), 4)], int(len(num))


def gate():
    res = {}
    for a, b in GATE:
        res[b] = done(b) and all(open(os.path.join(D, a, f), "rb").read() == open(os.path.join(D, b, f), "rb").read()
                                 for f in ("log.csv", "diag.csv"))
    return res


def score():
    S = {"gate": gate()}
    for dl in "SM":
        S[f"survivors_TX[{dl}]"] = sum(ok(f"rpTXd{dl}{k}") for k in T)
        S[f"survivors_HAND[{dl}]"] = sum(ok(f"rpHANDd{dl}{k}") for k in T)
        ks = [k for k in T if ok(f"rpTXd{dl}{k}") and ok(f"rpHANDd{dl}{k}")]
        X = {k: stats(f"rpTXd{dl}{k}") for k in ks}
        H = {k: stats(f"rpHANDd{dl}{k}") for k in ks}
        ks = [k for k in ks if X[k] and H[k] and not any(np.isnan(v) for v in list(X[k].values()) + list(H[k].values()))]
        S[f"pairs[{dl}]"] = ks
        for m in ("ill", "sel", "tox_share", "enc_tox", "enc_good", "n", "bites"):
            S[f"{m}_TX/HAND[{dl}]"], S[f"n_pairs_{m}[{dl}]"] = boot_ratio([X[k][m] for k in ks], [H[k][m] for k in ks])
        S[f"ill_TX[{dl}]"] = round(float(np.mean([X[k]["ill"] for k in ks])), 5) if ks else float("nan")
        S[f"ill_HAND[{dl}]"] = round(float(np.mean([H[k]["ill"] for k in ks])), 5) if ks else float("nan")
    # TX-6: share of the EVO illness gain at M recovered by the transplant: (HAND - TX) / (HAND - EVO), paired tags
    ks = [k for k in T if ok(f"rpTXdM{k}") and ok(f"rpHANDdM{k}") and ok(f"rpEVOdM{k}")]
    tr = [(stats(f"rpHANDdM{k}"), stats(f"rpTXdM{k}"), stats(f"rpEVOdM{k}")) for k in ks]
    tr = [(h["ill"], x["ill"], e["ill"]) for h, x, e in tr if h and x and e]
    S["TX-6_recovery[M]"] = [float("nan")] * 3
    S["TX-6_note"] = ""
    if len(tr) >= 15:
        a = np.array(tr)
        ix = np.random.default_rng(0).integers(0, len(a), (10000, len(a)))
        m = a[ix].mean(1)
        gap = m[:, 0] - m[:, 2]
        S["TX-6_gap_HAND-EVO[M]"] = [round(float(a[:, 0].mean() - a[:, 2].mean()), 5),
                                     round(float(np.percentile(gap, 2.5)), 5), round(float(np.percentile(gap, 97.5)), 5)]
        if (gap <= 0).any():  # red-team 12-01: the denominator must stay away from 0 in every resample
            S["TX-6_note"] = "unscorable: HAND - EVO <= 0 in some resample"
        else:
            rec = (m[:, 0] - m[:, 1]) / gap
            mm = a.mean(0)
            S["TX-6_recovery[M]"] = [round(float((mm[0] - mm[1]) / (mm[0] - mm[2])), 4),
                                     round(float(np.percentile(rec, 2.5)), 4), round(float(np.percentile(rec, 97.5)), 4)]
    S["n_TX-6"] = len(tr)

    def v(key, test):
        x = S[key]
        return "unscorable" if np.isnan(x[0]) else bool(test(x))
    def three(key):  # red-team 12-01: three-way reading with a 0.95 margin (EVO effect at M about 0.90)
        x = S[key]
        if np.isnan(x[0]):
            return "unscorable"
        return ("reduction" if x[2] < 1 else "harmful" if x[1] > 1 else "does not reproduce" if x[1] > 0.95
                else "inconclusive")
    S["readings"] = {"TX-1": three("ill_TX/HAND[M]"), "TX-2": three("ill_TX/HAND[S]")}
    S["verdicts"] = {
        "TX-G": all(S["gate"].values()),
        "TX-0": S["survivors_TX[S]"] >= 18 and S["survivors_TX[M]"] >= 18,
        "TX-1": v("ill_TX/HAND[M]", lambda x: x[2] < 1),
        "TX-2": v("ill_TX/HAND[S]", lambda x: x[2] < 1),
        "TX-3": v("sel_TX/HAND[M]", lambda x: x[2] < 1),
        "TX-3S": v("sel_TX/HAND[S]", lambda x: x[2] < 1),
        "TX-4": v("n_TX/HAND[M]", lambda x: x[2] < 1),
        "TX-5": all(v(f"enc_{e}_TX/HAND[{dl}]", lambda x: 0.98 <= x[1] and x[2] <= 1.02) is True
                    for e in ("tox", "good") for dl in "SM"),  # manipulation check: exposure unchanged
        "TX-6": v("TX-6_recovery[M]", lambda x: x[0] >= 0.5 and x[1] > 0),
    }
    return S


if __name__ == "__main__":
    S = {"gate": gate()} if "--gate" in sys.argv else score()
    print(json.dumps(S, indent=1))
    if "--gate" not in sys.argv:
        json.dump(S, open(os.path.join(D, "..", "tx_score.json"), "w"), indent=1)
