"""Paper-3 addenda unit tests (designs/expRPA_addenda.md). Runs on a worker (amd-1), CPU, 1 thread.
  python test_rpa.py     (prints PASS/FAIL per test, exit code 1 on any FAIL)
1. slots: the window mask of sim2._rw_update credits 0..4, 0..5, 1..6, 3..8, 4..9 for c 1.5, 2.5, 3.5, 5.5, 6.5 (w 2.5).
2. configs: each "o" arm equals its base arm except st_cost_now (True -> False); each rpP arm equals rpTXdM except WIN0.
3. unchanged: rpHANDd{S,M} and rpTXdM log.csv + diag.csv at this commit == at the Exp RP-TX commit (env RP_TX,
   default c36b92c), 400 steps.
4. not inert: rpHANDdMo vs rpHANDdM and rpP25dM vs rpTXdM diverge in diag.csv by t = 400; rpP25dM logs wc 2.5 / ww 2.5
   with sd 0 in every row.
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

import torch

import j2live

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
TMP = tempfile.mkdtemp(prefix="rpatest_")


def run(arm, root=HERE, tag="_rpatest"):
    od = os.path.join(TMP, os.path.basename(root) + "_" + arm)
    r = subprocess.run([sys.executable, os.path.join(root, "j2live.py"), "--arm", arm, "--tag", tag, "--worlds", "1",
                        "--steps", "400", "--cost-h", "1", "--diag", "1", "--device", "cpu", "--outdir", od],
                       env=ENV, cwd=root, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:])
        raise RuntimeError(f"run {arm} in {root} failed")
    return od


def slots(c, w, k=21):  # the expression used in sim2._rw_update (rw_win_gene)
    idx = torch.arange(k, dtype=torch.float32)
    return [int(i) for i in ((idx - torch.tensor(c)).abs() <= torch.tensor(w)).nonzero().view(-1)]


def test_slots():
    want = {1.5: [0, 1, 2, 3, 4], 2.5: [0, 1, 2, 3, 4, 5], 3.5: [1, 2, 3, 4, 5, 6], 5.5: [3, 4, 5, 6, 7, 8],
            6.5: [4, 5, 6, 7, 8, 9]}
    got = {c: slots(c, 2.5) for c in want}
    print("  slots", got)
    return got == want


def test_configs():
    A, ok = j2live.ARMS, True
    for n in ("rpHANDdS", "rpHANDdM", "rpEVOdS", "rpEVOdM", "rpTXdS", "rpTXdM"):
        a, b = A[n], A[n + "o"]
        d = {k for k in set(a["cfg"]) | set(b["cfg"]) if a["cfg"].get(k) != b["cfg"].get(k)}
        same = all(a[k] == b[k] for k in a if k != "cfg") and set(a) == set(b)
        good = d == {"st_cost_now"} and a["cfg"]["st_cost_now"] is True and b["cfg"]["st_cost_now"] is False and same
        print(f"  {n}o: cfg diff {sorted(d)}, rest same {same}: {good}")
        ok &= good
    for c in (15, 25, 35, 55, 65):
        a, b = A["rpTXdM"], A[f"rpP{c}dM"]
        d = {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
        good = d == {"WIN0"} and b["WIN0"] == ((c / 10, c / 10), (2.5, 2.5))
        print(f"  rpP{c}dM: diff {sorted(d)}, WIN0 {b['WIN0']}: {good}")
        ok &= good
    return ok


def test_unchanged():
    base = os.environ.get("RP_TX", "c36b92c")
    root = os.path.join(TMP, "tx_" + base)
    os.makedirs(root)
    a = subprocess.run(["git", "archive", base], cwd=HERE, capture_output=True)
    subprocess.run(["tar", "-x", "-C", root], input=a.stdout, check=True)
    if os.path.isdir(os.path.join(HERE, "archive")) and not os.path.isdir(os.path.join(root, "archive")):
        shutil.copytree(os.path.join(HERE, "archive"), os.path.join(root, "archive"))
    ok = True
    for arm in ("rpHANDdS", "rpHANDdM", "rpTXdM"):
        x, y = run(arm), run(arm, root=root)
        for f in ("log.csv", "diag.csv"):
            same = open(os.path.join(x, f), "rb").read() == open(os.path.join(y, f), "rb").read()
            print(f"  {arm} {f} == {base}: {same}")
            ok &= same
    return ok


def test_not_inert():
    ok = True
    for p, q in (("rpHANDdM", "rpHANDdMo"), ("rpTXdM", "rpP25dM")):
        x, y = run(p), run(q)
        diff = open(os.path.join(x, "diag.csv"), "rb").read() != open(os.path.join(y, "diag.csv"), "rb").read()
        print(f"  {q} vs {p} diag differ by t = 400: {diff}")
        ok &= diff
    R = [x for x in csv.DictReader(open(os.path.join(TMP, os.path.basename(HERE) + "_rpP25dM", "log.csv")))
         if x.get("wc", "") != ""]
    good = len(R) > 0 and all(float(x["wc"]) == 2.5 and float(x["ww"]) == 2.5 and float(x["wc_sd"]) == 0
                              and float(x["ww_sd"]) == 0 for x in R)
    print(f"  rpP25dM fixed: rows {len(R)}, {good}")
    return ok and good


if __name__ == "__main__":
    res = [(n, f()) for n, f in (("1 slots", test_slots), ("2 configs", test_configs), ("3 unchanged", test_unchanged),
                                 ("4 not inert", test_not_inert))]
    for n, ok in res:
        print(("PASS " if ok else "FAIL ") + n)
    sys.exit(0 if all(ok for _, ok in res) else 1)
