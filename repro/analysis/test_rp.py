"""Exp RP unit tests (designs/expRP_evolved_credit_window.md, section 3). Each test runs j2live.py for 400 steps, one
world, --cost-h 1 --diag 1, 1 thread, on the CPU.
  python test_rp.py            (all four; prints PASS/FAIL per test, exit code 1 on any FAIL)
1. identity: rpFIXd{S,M} (gene window pinned at the hand window, not mutating) == rpHANDd{S,M}: diag.csv identical,
   log.csv identical in every column except the window columns (blank in HAND).
2. flag off: g0dMcn and g4dSckn log.csv + diag.csv identical to the code at the pre-RP commit (env RP_BASE, default
   adca394; run from a `git archive` copy).
3. inheritance / mutation: WIDE (window loci not in mut_mask) keeps wc = 10, ww = 10, sd 0 in every row; EVO (sd 0.5)
   has wc_sd > 0 by t = 400 and every agent's loci are inside the clamp range when read.
4. logging: RP arms write wc, wc_sd, ww, ww_sd, ill; non-RP arms keep the old header.
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
TMP = tempfile.mkdtemp(prefix="rptest_")


def run(arm, root=HERE, tag="_rptest"):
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


def test_identity():
    ok = True
    for d in ("S", "M"):
        a, b = run(f"rpHANDd{d}"), run(f"rpFIXd{d}")
        same_diag = open(os.path.join(a, "diag.csv"), "rb").read() == open(os.path.join(b, "diag.csv"), "rb").read()
        ra, rb = rows(os.path.join(a, "log.csv")), rows(os.path.join(b, "log.csv"))
        skip = {"wc", "wc_sd", "ww", "ww_sd"}
        same_log = len(ra) == len(rb) and all({k: v for k, v in x.items() if k not in skip} ==
                                              {k: v for k, v in y.items() if k not in skip} for x, y in zip(ra, rb))
        print(f"  identity {d}: diag {same_diag}, log {same_log}, rows {len(ra)}")
        if not same_diag:
            da, db = rows(os.path.join(a, "diag.csv")), rows(os.path.join(b, "diag.csv"))
            for x, y in zip(da, db):
                dif = {k: (x[k], y[k]) for k in x if x[k] != y[k]}
                if dif:
                    print("   first diag difference:", dif)
                    break
        ok &= same_diag and same_log
    return ok


def test_flag_off():
    head = os.path.join(TMP, "head")
    os.makedirs(head)
    arch = subprocess.run(["git", "archive", os.environ.get("RP_BASE", "adca394")], cwd=HERE, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", head], input=arch, check=True)
    shutil.copytree(os.path.join(HERE, "archive"), os.path.join(head, "archive"), dirs_exist_ok=True)  # founders (untracked)
    ok = True
    for arm in ("g0dMcn", "g4dSckn"):
        a, b = run(arm, root=head), run(arm)
        for f in ("log.csv", "diag.csv"):
            s = open(os.path.join(a, f), "rb").read() == open(os.path.join(b, f), "rb").read()
            print(f"  flag off {arm} {f}: {s}")
            ok &= s
    return ok


def test_inheritance():
    wide = rows(os.path.join(run("rpWIDEdM"), "log.csv"))
    evo = rows(os.path.join(run("rpEVOdM"), "log.csv"))
    w_ok = all(float(r["wc"]) == 10.0 and float(r["ww"]) == 10.0 and float(r["wc_sd"]) == 0.0 and float(r["ww_sd"]) == 0.0
               for r in wide if r["wc"] != "")
    e_ok = float(evo[-1]["wc_sd"]) > 0 and float(evo[-1]["ww_sd"]) > 0
    rng = all(0 <= float(r["wc"]) <= 20 and 0 <= float(r["ww"]) <= 10 for r in evo if r["wc"] != "")
    print(f"  WIDE fixed: {w_ok}; EVO wc_sd/ww_sd at end {evo[-1]['wc_sd']}/{evo[-1]['ww_sd']} (gen {evo[-1]['gen']}); in range {rng}")
    return w_ok and e_ok and rng


def test_logging():
    h_rp = open(os.path.join(TMP, "alife_rpEVOdM", "log.csv")).readline().strip().split(",")
    h_old = open(os.path.join(TMP, "alife_g0dMcn", "log.csv")).readline().strip().split(",")
    ok = h_rp[-5:] == ["wc", "wc_sd", "ww", "ww_sd", "ill"] and "wc" not in h_old and "ill" not in h_old
    print(f"  RP header tail {h_rp[-5:]}; old header has wc: {'wc' in h_old}")
    return ok


if __name__ == "__main__":
    res = {}
    for name, fn in (("1 identity", test_identity), ("2 flag off", test_flag_off), ("3 inheritance", test_inheritance),
                     ("4 logging", test_logging)):
        res[name] = fn()
        print(("PASS " if res[name] else "FAIL ") + name, flush=True)
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0 if all(res.values()) else 1)
