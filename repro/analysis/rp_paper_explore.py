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
    From the end-of-run window buffer (rwq sign = plant type, rwm = eat decision; 21 slots for EVO / TX, rw_hi + 1 =
    4 (S) or 11 (M) for HAND), every pair of eat decisions k steps apart in an agent's buffer: the share of pairs with
    the same plant type, against a permutation baseline (each agent's own bites in random order), and the same for
    pairs whose reference bite is the agent's minority type (proxy for a toxic bite; agents with >= 2 minority bites).
    Also the window-weighted share over (credited slot, causal slot) pairs of HAND's and TX's own windows, and the
    average over lags 1-10. See same_type(). One snapshot per run (its last steps), 20 runs per arm and delay; it does not know which bites
    were toxic. Also the share of EVO agents whose raw centre gene c is <= 0 (on the lower clamp).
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


def boot(v, seed=0, nd=4):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) == 0:  # e.g. HAND at S: a 4-slot buffer cannot hold 2 bites of a strict minority type (undefined)
        return [float("nan")] * 3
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
    """Per run, for each lag k: (observed same-type share over bite pairs k apart, the share expected if each agent's
    bites were randomly reordered (permutation baseline; keeps each agent's own type mix), and the same two numbers for
    pairs whose reference bite is of the agent's minority type within its buffer (a proxy for a toxic bite: agents eat
    mostly the currently nutritious type; the toxic share of bites is about 0.10-0.15 in these runs))."""
    _, _, q, m = endstate(run)
    s = np.sign(q)
    b = m > 0
    B = b.sum(1)
    n0 = ((s > 0) & b).sum(1)
    mino = np.where(n0 < B - n0, 1.0, np.where(n0 > B - n0, -1.0, 0.0))  # minority type sign; 0 = tie / none
    n_min = np.minimum(n0, B - n0)
    perm_same = np.where(B > 1, (n0 * (n0 - 1) + (B - n0) * (B - n0 - 1)) / np.maximum(B * (B - 1), 1), np.nan)
    perm_min = np.where(B > 1, (n_min - 1) / np.maximum(B - 1, 1), np.nan)
    out = {}
    for k in range(1, s.shape[1]):
        both = b[:, :-k] & b[:, k:]
        same = (s[:, :-k] == s[:, k:]) & both
        w = both.sum(1)
        obs = same.sum() / both.sum() if both.sum() else np.nan
        base = np.nansum(w * perm_same) / w.sum() if w.sum() else np.nan
        ra = both & (s[:, :-k] == mino[:, None])  # reference = earlier-index bite, minority type
        rb = both & (s[:, k:] == mino[:, None])  # reference = later-index bite, minority type
        nref = ra.sum(1) + rb.sum(1)
        hit = (ra & (s[:, k:] == mino[:, None])).sum(1) + (rb & (s[:, :-k] == mino[:, None])).sum(1)
        ok = (mino != 0) & (n_min >= 2)
        obs_m = hit[ok].sum() / nref[ok].sum() if nref[ok].sum() else np.nan
        base_m = (nref[ok] * perm_min[ok]).sum() / nref[ok].sum() if nref[ok].sum() else np.nan
        out[k] = (obs, base, obs_m, base_m)
    return out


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
        c_all = np.concatenate([endstate(f"rpEVOd{dl}{k}")[0] for k in T])
        S[f"EVO_share_c_at_floor[{dl}]"] = round(float((c_all <= 0).mean()), 4)  # raw c <= 0: clamped to 0 when used
        for arm in ("HAND", "EVO", "TX"):
            res = [same_type(f"rp{arm}d{dl}{k}") for k in T]
            for lag in (1, 2, 3, 5, 10):
                if lag in res[0]:
                    for i_, nm in enumerate(("obs", "perm", "obs_minority", "perm_minority")):
                        S[f"same_type_{nm}_lag{lag}_{arm}[{dl}]"] = boot([r[lag][i_] for r in res])
            # window-weighted: minority-referenced same-type share over the (credited slot j, causal slot d) pairs of
            # this arm's own window, j != d, d uniform over the delay range, using this arm's own lag profile
            win = {"HAND": DELAY[dl], "TX": (int(np.nonzero(tx)[0][0]), int(np.nonzero(tx)[0][-1]))}.get(arm)
            lo_, hi_ = DELAY[dl]
            if win is not None:
                pr = [(j, d_) for d_ in range(lo_, hi_ + 1) for j in range(win[0], win[1] + 1) if j != d_]
                if all(abs(j - d_) in res[0] for j, d_ in pr):
                    for i_, nm in ((2, "obs"), (3, "perm")):
                        S[f"window_minority_same_{nm}_{arm}[{dl}]"] = boot([np.mean([r[abs(j - d_)][i_] for j, d_ in pr])
                                                                         for r in res])
            lags = [g for g in range(1, 11) if g in res[0]]
            if len(lags) == 10:
                for i_, nm in ((2, "obs"), (3, "perm")):
                    S[f"lagavg1-10_minority_same_{nm}_{arm}[{dl}]"] = boot([np.mean([r[g][i_] for g in lags]) for r in res])
    nz = [endstate(f"rp{a}d{dl}{k}") for a in ("HAND", "EVO", "TX") for dl in "SM" for k in T]
    S["buffer_eat_decisions_all"] = int(sum((e[3] > 0).sum() for e in nz))
    S["buffer_eat_decisions_zero_cue"] = int(sum(((e[3] > 0) & (e[2] == 0)).sum() for e in nz))  # empty-cell cue check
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
