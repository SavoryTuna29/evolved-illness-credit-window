"""EXPLORATORY (RP+TX paper, lead 12-01; not preregistered; existing outputs only, no new runs).
  python rp_paper_explore.py   -> runs/rp_paper_explore.json

(1) EVO window spread and movement (point 2 of the lead's brief: why does the fixed window beat EVO?)
    From log.csv: wc_sd, ww_sd (population sd of the window genes) averaged over the regular rows of the last 5
    generations ("ends inside" rule as tx_score.py), and the drift of the population mean wc and ww between
    generations 75-80 and the last 5.
    From runs/rp_endstate (rp_endstate_extract.py): each living agent's credited slot set {i : |i - c| <= w} with sim2's
    clamps; the share of agents whose set is exactly the TX set (0..2 at S, 2..7 at M), the share crediting each slot,
    and the mean number of causal (inside the delay range) and non-causal slots credited.
(2) Plant type of consecutive bites (point 3: the "recent bites are the same plant type" hypothesis)
    From the end-of-run window buffer (rwq sign = plant type, rwm = eat decision), every pair of eat decisions k steps
    apart in an agent's buffer: share of pairs with the same plant type, against the chance level p^2 + (1-p)^2 from the
    run's own type mix. One snapshot per run (the last 21 steps), 20 runs per arm and delay.
    Also the expected type match between a credited bite and the causal bite, for the hand window and the TX window at
    each delay: delay d uniform over the delay range, credited slot j uniform over the window's slots that hold a bite;
    match(j, d) = same-type share at lag |j - d| (1 at lag 0). This uses only bites with a stored eat decision; it does
    not know which bites were toxic.
(3) Per-arm means of illness (onset-steps per agent-step) and population n (tx_score.stats), and illness TX/EVO directly (tx_score.stats, same window and pair rules; ratio of means, paired bootstrap as
    tx_score.boot_ratio). TX-6 is the preregistered form of this comparison at M; this adds S and the plain ratio.
Statistics: means over runs (tags) with a 95% percentile bootstrap over tags (10,000 resamples, numpy rng seed 0).
"""
import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("RP_DIR") or os.path.join(HERE, "runs", "j2live")
E = os.environ.get("RP_END") or os.path.join(HERE, "runs", "rp_endstate")
T = [f"_rp{k}" for k in range(2, 22)]
DELAY = {"S": (1, 3), "M": (5, 10)}
TXWIN = {"S": (1.0, 1.0), "M": (4.5, 2.5)}
HANDWIN = {"S": (1, 3), "M": (5, 10)}


def boot(v, seed=0, nd=4):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    m = v[np.random.default_rng(seed).integers(0, len(v), (10000, len(v)))].mean(1)
    return [round(float(v.mean()), nd), round(float(np.percentile(m, 2.5)), nd), round(float(np.percentile(m, 97.5)), nd)]


def log_rows(run):
    L = list(csv.DictReader(open(os.path.join(D, run, "log.csv"))))
    R = [x for x in L if int(x["t"]) % 200 == 0 and x["gen"] != ""]
    return L, R


def last5(run):
    L, R = log_rows(run)
    g_end = float(L[-1]["gen"] or R[-1]["gen"])
    t_from = next(int(x["t"]) for x in R if float(x["gen"]) >= g_end - 5)
    return [x for x in R if int(x["t"]) >= t_from], R, g_end


def spread(run):
    W, R, g_end = last5(run)
    early = [x for x in R if g_end - 25 <= float(x["gen"]) < g_end - 20]
    f = lambda rows, k: float(np.mean([float(x[k]) for x in rows]))
    return dict(wc_sd=f(W, "wc_sd"), ww_sd=f(W, "ww_sd"), wc=f(W, "wc"), ww=f(W, "ww"),
                dwc=f(W, "wc") - f(early, "wc") if early else float("nan"),
                dww=f(W, "ww") - f(early, "ww") if early else float("nan"))


def endstate(run):
    rows = list(csv.reader(open(os.path.join(E, run + ".csv"))))
    k = sum(h.startswith("q") for h in rows[0])  # buffer length: 21 for EVO / TX, rw_hi + 1 for HAND
    a = np.array(rows[1:], float)
    return a[:, 0], a[:, 1], a[:, 2:2 + k], a[:, 2 + k:2 + 2 * k]


def slots(c, w):
    c, w = np.clip(c, 0, 20), np.clip(w, 0, 10)
    i = np.arange(21)
    return np.abs(i[None, :] - c[:, None]) <= w[:, None]


def same_type(run):
    _, _, q, m = endstate(run)
    s = np.sign(q)
    p0 = (s[m > 0] > 0).mean()
    ag = {}
    for k in range(1, 21):
        if k >= s.shape[1]:
            ag[k] = float("nan")
            continue
        both = (m[:, :-k] > 0) & (m[:, k:] > 0)
        same = (s[:, :-k] == s[:, k:]) & both
        ag[k] = same.sum() / both.sum() if both.sum() else float("nan")
    return ag, p0 ** 2 + (1 - p0) ** 2


def expected_match(ag, win, dl):
    lo, hi = DELAY[dl]
    js = range(win[0], win[1] + 1)
    vals = [1.0 if j == d else ag[abs(j - d)] for d in range(lo, hi + 1) for j in js]
    return float(np.mean(vals))


if __name__ == "__main__":
    S = {}
    for dl in "SM":
        sp = [spread(f"rpEVOd{dl}{k}") for k in T]
        for key in ("wc_sd", "ww_sd", "wc", "ww", "dwc", "dww"):
            S[f"EVO_{key}[{dl}]"] = boot([x[key] for x in sp])
        tx = slots(np.array([TXWIN[dl][0]]), np.array([TXWIN[dl][1]]))[0]
        lo, hi = DELAY[dl]
        causal = np.zeros(21, bool)
        causal[lo:hi + 1] = True
        share_tx, n_causal, n_non, per_slot, n_ag = [], [], [], [], []
        for k in T:
            c, w, _, _ = endstate(f"rpEVOd{dl}{k}")
            sl = slots(c, w)
            share_tx.append(float((sl == tx[None, :]).all(1).mean()))
            n_causal.append(float(sl[:, causal].sum(1).mean()))
            n_non.append(float(sl[:, ~causal].sum(1).mean()))
            per_slot.append(sl.mean(0))
            n_ag.append(len(c))
        S[f"EVO_share_agents_TX_slotset[{dl}]"] = boot(share_tx)
        S[f"EVO_n_causal_slots[{dl}]"] = boot(n_causal)
        S[f"EVO_n_noncausal_slots[{dl}]"] = boot(n_non)
        S[f"EVO_slot_inclusion[{dl}]"] = [round(float(x), 3) for x in np.mean(per_slot, 0)]
        S[f"EVO_agents_at_end[{dl}]"] = int(np.sum(n_ag))
        for arm in ("HAND", "EVO", "TX"):
            res = [same_type(f"rp{arm}d{dl}{k}") for k in T]
            for lag in (1, 2, 3, 5, 10):
                if not np.isnan(res[0][0][lag]):
                    S[f"same_type_lag{lag}_{arm}[{dl}]"] = boot([r[0][lag] for r in res])
            S[f"same_type_chance_{arm}[{dl}]"] = boot([r[1] for r in res])
            S[f"same_type_profile_{arm}[{dl}]"] = [round(float(np.mean([r[0][g] for r in res])), 4) for g in range(1, 21)
                                                 if not np.isnan(res[0][0][g])]
            if arm == "HAND":
                S[f"match_handwin[{dl}]"] = boot([expected_match(r[0], HANDWIN[dl], dl) for r in res])
                txs = np.nonzero(tx)[0]
                S[f"match_txwin[{dl}]"] = boot([expected_match(r[0], (int(txs[0]), int(txs[-1])), dl) for r in res])
    os.environ.setdefault("TX_DIR", D)
    import tx_score as X
    for dl in "SM":
        ks = [k for k in T if X.ok(f"rpTXd{dl}{k}") and X.ok(f"rpEVOd{dl}{k}")]
        st = [(X.stats(f"rpTXd{dl}{k}"), X.stats(f"rpEVOd{dl}{k}")) for k in ks]
        st = [(a, b) for a, b in st if a and b]
        S[f"ill_TX/EVO[{dl}]"], S[f"n_pairs_TX/EVO[{dl}]"] = X.boot_ratio([a["ill"] for a, _ in st], [b["ill"] for _, b in st])
        S[f"n_TX/EVO[{dl}]"], _ = X.boot_ratio([a["n"] for a, _ in st], [b["n"] for _, b in st])
        for arm in ("HAND", "EVO", "TX"):  # per-arm means for Figure 2 (tx_score.stats, all 20 tags; every run survived)
            v = [X.stats(f"rp{arm}d{dl}{k}") for k in T if X.ok(f"rp{arm}d{dl}{k}")]
            S[f"ill_mean_{arm}[{dl}]"] = boot([x["ill"] for x in v if x], nd=5)
            S[f"n_mean_{arm}[{dl}]"] = boot([x["n"] for x in v if x], nd=1)
            S[f"n_runs_{arm}[{dl}]"] = sum(1 for x in v if x)
    print(json.dumps(S, indent=1))
    json.dump(S, open(os.path.join(os.path.dirname(D), "rp_paper_explore.json"), "w"), indent=1)
