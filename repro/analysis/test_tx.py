"""Exp RP-TX unit tests (designs/expRPTX_window_transplant.md). Runs on a worker (amd-1), CPU, 1 thread.
  python test_tx.py     (prints PASS/FAIL per test, exit code 1 on any FAIL)
1. slots: the window mask expression of sim2._rw_update credits exactly slots 0..2 for (c 1, w 1) and 2..7 for
   (c 4.5, w 2.5), and 1..3 / 5..10 for the hand windows (c 2, w 1) / (c 7.5, w 2.5).
2. fixed: rpTXd{S,M} (400 steps) log wc / ww at exactly (1, 1) / (4.5, 2.5) with sd 0 in every row.
3. HAND unchanged: rpHANDd{S,M} log.csv + diag.csv at this commit == at the RP main-block commit (env RP_MAIN,
   default efa4cff; `git archive` copy, archive/ founders copied in, as test_rp.py test 2).
4. differs: rpTXdM and rpHANDdM diverge somewhere in diag.csv by t = 400 (the transplant is not inert).
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

import torch

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
TMP = tempfile.mkdtemp(prefix="txtest_")


def run(arm, root=HERE, tag="_txtest"):
    od = os.path.join(TMP, os.path.basename(root) + "_" + arm)
    r = subprocess.run([sys.executable, os.path.join(root, "j2live.py"), "--arm", arm, "--tag", tag, "--worlds", "1",
                        "--steps", "400", "--cost-h", "1", "--diag", "1", "--device", "cpu", "--outdir", od],
                       env=ENV, cwd=root, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:])
        raise RuntimeError(f"run {arm} in {root} failed")
    return od


def rows(p):
    return list(csv.DictReader(open(p)))


def slots(c, w, k=21):  # the expression used in sim2._rw_update (rw_win_gene)
    idx = torch.arange(k, dtype=torch.float32)
    return [int(i) for i in ((idx - torch.tensor(c)).abs() <= torch.tensor(w)).nonzero().view(-1)]


def test_slots():
    want = {(1.0, 1.0): [0, 1, 2], (4.5, 2.5): [2, 3, 4, 5, 6, 7], (2.0, 1.0): [1, 2, 3], (7.5, 2.5): list(range(5, 11))}
    got = {k: slots(*k) for k in want}
    print("  slots", got)
    return got == want


def test_fixed():
    ok = True
    for d, (c, w) in (("S", (1.0, 1.0)), ("M", (4.5, 2.5))):
        R = rows(os.path.join(run(f"rpTXd{d}"), "log.csv"))
        R = [x for x in R if x.get("wc", "") != ""]
        good = len(R) > 0 and all(float(x["wc"]) == c and float(x["ww"]) == w and float(x["wc_sd"]) == 0
                                  and float(x["ww_sd"]) == 0 for x in R)
        print(f"  fixed {d}: rows {len(R)}, {good}")
        ok &= good
    return ok


def test_hand_unchanged():
    base = os.environ.get("RP_MAIN", "efa4cff")
    root = os.path.join(TMP, "main_" + base)
    os.makedirs(root)
    a = subprocess.run(["git", "archive", base], cwd=HERE, capture_output=True)
    subprocess.run(["tar", "-x", "-C", root], input=a.stdout, check=True)
    if os.path.isdir(os.path.join(HERE, "archive")) and not os.path.isdir(os.path.join(root, "archive")):
        shutil.copytree(os.path.join(HERE, "archive"), os.path.join(root, "archive"))
    ok = True
    for d in ("S", "M"):
        x, y = run(f"rpHANDd{d}"), run(f"rpHANDd{d}", root=root)
        for f in ("log.csv", "diag.csv"):
            same = open(os.path.join(x, f), "rb").read() == open(os.path.join(y, f), "rb").read()
            print(f"  HAND {d} {f} == {base}: {same}")
            ok &= same
    return ok


def test_differs():
    x, y = run("rpHANDdM"), run("rpTXdM")
    diff = open(os.path.join(x, "diag.csv"), "rb").read() != open(os.path.join(y, "diag.csv"), "rb").read()
    print(f"  TX vs HAND diag differ by t = 400: {diff}")
    return diff


if __name__ == "__main__":
    res = [(n, f()) for n, f in (("1 slots", test_slots), ("2 fixed", test_fixed), ("3 HAND unchanged", test_hand_unchanged),
                                 ("4 differs", test_differs))]
    for n, ok in res:
        print(("PASS " if ok else "FAIL ") + n)
    sys.exit(0 if all(ok for _, ok in res) else 1)
