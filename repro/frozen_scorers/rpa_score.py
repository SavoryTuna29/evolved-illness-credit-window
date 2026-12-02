"""Paper-3 addenda scorer (designs/expRPA_addenda.md). FROZEN with the prereg (sha256 in designs/expRPA_addenda.sha256)
before any addendum run.
  python rpa_score.py           -> runs/rpa_score.json
  python rpa_score.py --gate    -> determinism gate only (main-block reruns at the addenda commit)

Per-run statistics are Exp RP-TX's, unchanged (copied from tx_score.py, frozen at c36b92c): last 5 generations, a
200-step log row counts when its interval ENDS inside the window; diag rows of both groups summed; `ill` = onset-steps
per agent-step (coincident onsets count once, which biases ratios toward 1); `sel` = P(onset | toxic encounter) /
P(bite | good encounter); `n` = mean population over the window. Window centre c_end = rp_score.win_end (mean of the
logged population mean wc over the last 5 regular log rows).
A run survives (survivor counts: A-0, B-0*) when it finished with n_end >= 50. A surviving run enters analyses when no
statistic is NaN (a NaN arises only with zero good bites or encounters in the window). Pairs are formed per contrast
(not one pair set per delay as in tx_score): a tag counts when both runs enter; ratios are ratios of means with a
10,000-draw paired bootstrap over tags (rng seed 0); fewer than 15 pairs = unscorable. Differences (c_end) are means of
paired differences with the same bootstrap. Added to tx_score's statistics: tox_bites = diag's bite*_tox per agent-step,
descriptive for addendum A only (with cost at the bite a toxic bite does not raise in_plant, so diag undercounts it).
Addendum A (cost deferred to illness onset, arms suffix "o"; AMD class, tags _rp2.._rp21). Primary: A-1.
Addendum B (fixed-window centre sweep at M, cost at the bite, w 2.5). AMD block: tags _rp2.._rp21 with the RP / RP-TX
main-block rpHANDdM (c 7.5) and rpTXdM (c 4.5) reused. msi block (own determinism class, never pooled with AMD): tags
_rp22.._rp41, every position run on msi. Primary: B-1 (AMD block).
"""
import csv
import json
import os
import sys

import numpy as np

D = os.environ.get("RPA_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs", "j2live")
TA = [f"_rp{k}" for k in range(2, 22)]
TM = [f"_rp{k}" for k in range(22, 42)]
POS = {1.5: "rpP15dM", 2.5: "rpP25dM", 3.5: "rpP35dM", 4.5: "rpTXdM", 5.5: "rpP55dM", 6.5: "rpP65dM", 7.5: "rpHANDdM"}
NEAR = {4.5, 5.5}  # within one slot of the evolved mean centre at M (Exp RP: 4.65); red-team M2: 3.5 is 1.15 away
GATE = [("rpHANDdM_rp2", "rpHANDdM_rp2_rparepro"), ("rpHANDdS_rp2", "rpHANDdS_rp2_rparepro"),
        ("rpTXdM_rp15", "rpTXdM_rp15_rparepro"), ("rpEVOdM_rp2", "rpEVOdM_rp2_rparepro")]  # red-team m1: EVO path
NAN = float("nan")


def lrows(run):
    return list(csv.DictReader(open(os.path.join(D, run, "log.csv"))))


def done(run):
    try:
        return "minutes" in json.load(open(os.path.join(D, run, "config.json")))
    except Exception:
        return False


def ok(run):
    return done(run) and int(lrows(run)[-1]["n"]) >= 50


def stats(run):  # tx_score.stats, unchanged except the added tox_bites (red-team m4; descriptive, addendum A only)
    L = lrows(run)
    R = [x for x in L if int(x["t"]) % 200 == 0 and x["gen"] != ""]
    g_end = float(L[-1]["gen"] or R[-1]["gen"])
    t_from = next(int(x["t"]) for x in R if float(x["gen"]) >= g_end - 5)
    W = [x for x in R if int(x["t"]) >= t_from and x.get("ill", "") != ""]
    if not W:
        return None
    ill = {int(x["t"]): float(x["ill"]) for x in W}
    Dg = [x for x in csv.DictReader(open(os.path.join(D, run, "diag.csv"))) if int(x["t1"]) in ill]
    st = sum(int(x["n_agent_steps"]) for x in Dg)
    if st == 0:
        return None
    eg = sum(int(x["enc0_good"]) + int(x["enc1_good"]) for x in Dg)
    et = sum(int(x["enc0_tox"]) + int(x["enc1_tox"]) for x in Dg)
    bg = sum(int(x["bite0_good"]) + int(x["bite1_good"]) for x in Dg)
    bt = sum(ill[int(x["t1"])] * int(x["n_agent_steps"]) for x in Dg)
    btd = sum(int(x["bite0_tox"]) + int(x["bite1_tox"]) for x in Dg)  # toxic bites as diag counts them (see docstring)
    return dict(ill=bt / st, tox_share=bt / (bg + bt) if bg + bt else NAN,
                sel=(bt / et) / (bg / eg) if et and eg and bg else NAN,
                enc_tox=et / st, enc_good=eg / st,
                n=float(np.mean([float(x["n"]) for x in W])), bites=(bg + bt) / st, tox_bites=btd / st)


def win_end(run, k="wc"):  # rp_score.win_end, unchanged
    R = [x for x in lrows(run) if int(x["t"]) % 200 == 0 and x["gen"] != "" and x.get(k, "") != ""][-5:]
    return float(np.mean([float(x[k]) for x in R])) if R else NAN


_C = {}


def st(run):
    if run not in _C:
        s = stats(run) if ok(run) else None
        _C[run] = s if s and not any(np.isnan(v) for v in s.values()) else None
    return _C[run]


def pairs(a, b, tags):
    return [k for k in tags if st(a + k) and st(b + k)]


def boot_ratio(num, den, seed=0):
    num, den = np.asarray(num, float), np.asarray(den, float)
    if len(num) < 15:
        return [NAN] * 3, int(len(num))
    ix = np.random.default_rng(seed).integers(0, len(num), (10000, len(num)))
    rb = num[ix].mean(1) / den[ix].mean(1)
    return [round(float(num.mean() / den.mean()), 4), round(float(np.percentile(rb, 2.5)), 4),
            round(float(np.percentile(rb, 97.5)), 4)], int(len(num))


def boot_diff(d, seed=0):
    d = np.asarray(d, float)
    if len(d) < 15:
        return [NAN] * 3, int(len(d))
    m = d[np.random.default_rng(seed).integers(0, len(d), (10000, len(d)))].mean(1)
    return [round(float(d.mean()), 4), round(float(np.percentile(m, 2.5)), 4),
            round(float(np.percentile(m, 97.5)), 4)], int(len(d))


MS = ("ill", "sel", "n", "enc_tox", "enc_good", "tox_share", "bites")


def ratio(S, key, a, b, tags, ms=MS):
    ks = pairs(a, b, tags)
    for m in ms:
        S[f"{m}_{key}"], S[f"npairs_{key}"] = boot_ratio([st(a + k)[m] for k in ks], [st(b + k)[m] for k in ks])


def gate():
    return {b: done(b) and all(open(os.path.join(D, a, f), "rb").read() == open(os.path.join(D, b, f), "rb").read()
                               for f in ("log.csv", "diag.csv")) for a, b in GATE}


def sweep(S, blk, tags):
    """Fixed-window positions at M. Positions with >= 15 usable runs are scorable. Common tags: usable at every scorable
    position; while there are fewer than 15, the scorable position with the fewest usable runs is dropped (ties: the
    earliest centre). argmin of mean ill over the common tags, and its bootstrap distribution (tags resampled jointly)."""
    for c in POS:  # every position against HAND (c 7.5) and TX (c 4.5); computed first (red-team M1: never skipped)
        if c != 7.5:
            ratio(S, f"P{c}/HAND_{blk}", POS[c], "rpHANDdM", tags)
        if c != 4.5:
            ratio(S, f"P{c}/TX_{blk}", POS[c], "rpTXdM", tags)
    S[f"survivors_{blk}"] = {str(c): sum(ok(a + k) for k in tags) for c, a in POS.items()}
    surv = {c: sum(bool(st(a + k)) for k in tags) for c, a in POS.items()}
    S[f"usable_{blk}"] = {str(c): v for c, v in surv.items()}
    sc = [c for c in POS if surv[c] >= 15]
    common = lambda cs: [k for k in tags if all(st(POS[c] + k) for c in cs)]
    dropped = [c for c in POS if c not in sc]
    while sc and len(common(sc)) < 15:
        c = min(sc, key=lambda c: (surv[c], c))
        sc.remove(c)
        dropped.append(c)
    ks = common(sc)
    S[f"sweep_positions_{blk}"], S[f"sweep_dropped_{blk}"], S[f"sweep_ntags_{blk}"] = sc, sorted(dropped), len(ks)
    for m in ("ill", "sel"):  # ill: B-1 / B-R2; sel (exposure-normalised): the co-reading B-1s (red-team M3)
        if len(sc) < 2:
            S[f"argmin_{m}_{blk}"], S[f"argmin_{m}_near_share_{blk}"] = NAN, NAN
            continue
        a = np.array([[st(POS[c] + k)[m] for c in sc] for k in ks])
        S[f"{m}_mean_{blk}"] = {str(c): round(float(v), 5) for c, v in zip(sc, a.mean(0))}
        ix = np.random.default_rng(0).integers(0, len(ks), (10000, len(ks)))
        am = np.array(sc)[a[ix].mean(1).argmin(1)]
        S[f"argmin_{m}_{blk}"] = float(sc[int(a.mean(0).argmin())])
        S[f"argmin_{m}_boot_{blk}"] = {str(c): round(float((am == c).mean()), 4) for c in sc}
        S[f"argmin_{m}_near_share_{blk}"] = round(float(np.isin(am, list(NEAR)).mean()), 4)
    if len(sc) >= 2:
        S[f"n_mean_{blk}"] = {str(c): round(float(np.mean([st(POS[c] + k)["n"] for k in ks])), 1) for c in sc}


def score():
    S = {"gate": gate()}
    for dl in "SM":  # Addendum A
        for arm in ("HAND", "EVO", "TX"):
            S[f"survivors_{arm}o[{dl}]"] = sum(ok(f"rp{arm}d{dl}o{k}") for k in TA)  # red-team m3: prereg's "usable"
        ratio(S, f"TXo/HANDo[{dl}]", f"rpTXd{dl}o", f"rpHANDd{dl}o", TA)
        ratio(S, f"EVOo/HANDo[{dl}]", f"rpEVOd{dl}o", f"rpHANDd{dl}o", TA)
        ratio(S, f"HANDo/HAND[{dl}]", f"rpHANDd{dl}o", f"rpHANDd{dl}", TA)  # descriptive: the cost-timing effect itself
        ratio(S, f"toxbites_TXo/HANDo[{dl}]", f"rpTXd{dl}o", f"rpHANDd{dl}o", TA, ms=("tox_bites",))  # m4, descriptive
        ks = [k for k in TA if st(f"rpEVOd{dl}o{k}")]
        S[f"c_end_EVOo[{dl}]"], S[f"n_c_end_EVOo[{dl}]"] = boot_diff([win_end(f"rpEVOd{dl}o{k}") for k in ks])
    ks = [k for k in TA if st(f"rpEVOdMo{k}") and st(f"rpEVOdSo{k}")]
    S["c_end_EVOo_M-S"], S["n_c_end_EVOo_M-S"] = boot_diff([win_end(f"rpEVOdMo{k}") - win_end(f"rpEVOdSo{k}") for k in ks])
    ks = [k for k in TA if st(f"rpEVOdMo{k}") and st(f"rpEVOdM{k}")]
    S["c_end_EVOo-EVO[M]"], S["n_c_end_EVOo-EVO[M]"] = boot_diff([win_end(f"rpEVOdMo{k}") - win_end(f"rpEVOdM{k}") for k in ks])
    sweep(S, "AMD", TA)  # Addendum B
    sweep(S, "msi", TM)

    def v(key, test):
        x = S[key]
        return "unscorable" if np.isnan(x[0]) else bool(test(x))
    u = lambda c: S["survivors_AMD"][str(c)]

    def three(key):  # paper 3's three-way reading (red-team m2)
        x = S[key]
        if np.isnan(x[0]):
            return "unscorable"
        return ("reduction" if x[2] < 1 else "harmful" if x[1] > 1 else "does not reproduce" if x[1] > 0.95
                else "inconclusive")
    near_ok = lambda blk: NEAR <= set(S[f"sweep_positions_{blk}"])
    S["readings"] = {"A-1": three("ill_TXo/HANDo[M]"), "A-2": three("ill_TXo/HANDo[S]")}
    S["verdicts"] = {
        "A-G": all(S["gate"].values()),
        "A-0": all(S[f"survivors_{a}o[{dl}]"] >= 18 for a in ("HAND", "EVO", "TX") for dl in "SM"),
        "A-1": v("ill_TXo/HANDo[M]", lambda x: x[2] < 1),
        "A-2": v("ill_TXo/HANDo[S]", lambda x: x[2] < 1),
        "A-3": v("c_end_EVOo[M]", lambda x: x[2] < 7.5),
        "A-4": v("c_end_EVOo_M-S", lambda x: x[1] > 0),
        "A-5": v("c_end_EVOo-EVO[M]", lambda x: -1 <= x[1] and x[2] <= 1),
        "A-6": v("n_TXo/HANDo[M]", lambda x: x[1] > 1),
        "A-7": v("ill_EVOo/HANDo[M]", lambda x: x[2] < 1),
        "A-1x": all(v(f"enc_{e}_TXo/HANDo[{dl}]", lambda x: 0.98 <= x[1] and x[2] <= 1.02) is True
                    for e in ("tox", "good") for dl in "SM"),  # exposure check, as paper 3's TX-5 (red-team M3)
        "B-0": all(u(c) >= 18 for c in (3.5, 5.5, 6.5)),
        "B-0b": u(2.5) >= 18,
        "B-0c": u(1.5) >= 18,
        "B-1": ("unscorable" if np.isnan(S["argmin_ill_AMD"]) or not near_ok("AMD")
                else bool(S["argmin_ill_AMD"] in NEAR and S["argmin_ill_near_share_AMD"] >= 0.8)),
        "B-1s": ("unscorable" if np.isnan(S["argmin_sel_AMD"]) or not near_ok("AMD")
                 else bool(S["argmin_sel_AMD"] in NEAR and S["argmin_sel_near_share_AMD"] >= 0.8)),
        "B-2": v("ill_P5.5/TX_AMD", lambda x: x[1] > 1),
        "B-3": v("ill_P3.5/TX_AMD", lambda x: x[1] > 1),
        "B-R1": v("ill_P4.5/HAND_msi", lambda x: x[2] < 1),
        "B-R2": ("unscorable" if np.isnan(S["argmin_ill_msi"]) or not near_ok("msi")
                 else bool(S["argmin_ill_msi"] in NEAR and S["argmin_ill_near_share_msi"] >= 0.8)),
    }
    return S


if __name__ == "__main__":
    S = {"gate": gate()} if "--gate" in sys.argv else score()
    print(json.dumps(S, indent=1))
    if "--gate" not in sys.argv:
        json.dump(S, open(os.path.join(D, "..", "rpa_score.json"), "w"), indent=1)
