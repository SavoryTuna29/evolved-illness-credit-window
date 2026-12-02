"""Re-derive every number quoted in paper.md from the run outputs in data/ (numpy only).

    python reproduce_numbers.py            # prints each number with its paper label, writes numbers.json

It runs, unchanged, the two scorers frozen with the pre-registrations (frozen_scorers/; their SHA-256 is checked
against the registered value first) and the post-scoring scripts in analysis/, all pointed at data/, and collects
their outputs under these label prefixes:
  P.   frozen_scorers/rp_score.py --pilot   pilot premise check (Exp RP, prereg section 6)
  RP.  frozen_scorers/rp_score.py           Exp RP verdicts and descriptives, as frozen
  DEV. analysis/rp_score_dev_rp4.py         RP-4 with the missing-data pair dropped (disclosed deviation)
  IMP. analysis/rp4_imputation_check.py     RP-4 with the missing HAND value imputed (sensitivity check)
  TX.  frozen_scorers/tx_score.py           Exp RP-TX verdicts and measures, as frozen
  X1.  analysis/rp_explore.py               exploratory EVO vs HAND intake / population (after RP scoring, before TX)
  X2.  analysis/rp_paper_explore.py         exploratory window spread, same-type bites, TX vs EVO (after TX scoring)
  A.   frozen_scorers/rpa_score.py          addenda A and B verdicts and measures, as frozen (section 11)
  C.   this script                          run counts
A label such as [TX.ill_TX/HAND[M]] in the paper is the key of that value in numbers.json. Each value is
[mean, 2.5%, 97.5%] for bootstrap results (10,000 resamples, numpy default_rng(0), resampling tags).
"""
import hashlib
import json
import os
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(H, "data")
REG = {"rp_score.py": "05d0090761698b293d2dae33984a5c6179d060b153c3801abaf0e86df5f8cf77",
       "tx_score.py": "4a6b76ce88eb8c43b08892e3c30b7fde096519328d499fd47ef82b04c3084f13",
       "rpa_score.py": "5d38e64f45a4ac0385fe80c61e3f4a8b5aa1c932165d1f310c9ff3e77d9193c1"}
ENV = dict(os.environ, RP_DIR=os.path.join(DATA, "j2live"), TX_DIR=os.path.join(DATA, "j2live"),
           RPA_DIR=os.path.join(DATA, "j2live"),
           RP_END=os.path.join(DATA, "rp_endstate"), PYTHONIOENCODING="utf-8",
           PYTHONPATH=os.pathsep.join([os.path.join(H, "frozen_scorers"), os.path.join(H, "analysis")]))
OUT = {}


def run(script, *args):
    subprocess.run([sys.executable, script, *args], env=ENV, cwd=H, check=True, stdout=subprocess.DEVNULL)


def take(prefix, fn):
    S = json.load(open(os.path.join(DATA, fn)))
    for k, v in S.items():
        if isinstance(v, dict) and k in ("verdicts", "readings", "gate"):
            for k2, v2 in v.items():
                OUT[f"{prefix}.{k}.{k2}"] = v2
        elif k == "pairs[S]" or k == "pairs[M]":
            OUT[f"{prefix}.{k}"] = len(v)
        else:
            OUT[f"{prefix}.{k}"] = v


if __name__ == "__main__":
    for f, h in REG.items():
        got = hashlib.sha256(open(os.path.join(H, "frozen_scorers", f), "rb").read()).hexdigest()
        OUT[f"C.sha256_matches_registration.{f}"] = got == h
    run(os.path.join("frozen_scorers", "rp_score.py"), "--pilot")
    run(os.path.join("frozen_scorers", "rp_score.py"))
    run(os.path.join("frozen_scorers", "tx_score.py"))
    run(os.path.join("frozen_scorers", "rpa_score.py"))
    run(os.path.join("analysis", "rp_score_dev_rp4.py"))
    run(os.path.join("analysis", "rp4_imputation_check.py"))
    run(os.path.join("analysis", "rp_explore.py"))
    run(os.path.join("analysis", "rp_paper_explore.py"))
    take("P", "rp_pilot_score.json")
    take("RP", "rp_score.json")
    take("DEV", "rp_score_dev_rp4.json")
    take("IMP", "rp4_imputation_check.json")
    take("TX", "tx_score.json")
    take("X1", "rp_explore.json")
    take("X2", "rp_paper_explore.json")
    take("A", "rpa_score.json")
    runs = sorted(os.listdir(os.path.join(DATA, "j2live")))
    main = {f"rp{a}d{d}" for a in ("HAND", "WIDE", "EVO", "EVOfar", "EVOshuf") for d in "SM"}
    OUT["C.runs_main_block"] = sum(r.rsplit("_", 1)[0] in main and r.split("_")[-1] in {f"rp{k}" for k in range(2, 22)}
                                   for r in runs)
    OUT["C.runs_TX"] = sum(r.rsplit("_", 1)[0] in ("rpTXdS", "rpTXdM") and r.split("_")[-1] in {f"rp{k}" for k in range(2, 22)}
                           for r in runs)
    OUT["C.runs_addendum_A"] = sum(r.rsplit("_", 1)[0].endswith("o") for r in runs)
    amd = {f"rp{k}" for k in range(2, 22)}
    OUT["C.runs_addendum_B_amd"] = sum(r.startswith("rpP") and r.split("_")[-1] in amd for r in runs)
    OUT["C.runs_addendum_B_intel"] = sum(r.split("_")[-1] in {f"rp{k}" for k in range(22, 42)} for r in runs)
    OUT["C.runs_addendum_gate"] = sum(r.endswith("_rparepro") for r in runs)
    OUT["C.runs_gate"] = sum(r.endswith("_txrepro") for r in runs)
    OUT["C.runs_pilot"] = sum("_rpp" in r for r in runs)
    for k, v in OUT.items():
        print(f"{k:52s} {v}")
    json.dump(OUT, open(os.path.join(H, "numbers.json"), "w"), indent=1)
