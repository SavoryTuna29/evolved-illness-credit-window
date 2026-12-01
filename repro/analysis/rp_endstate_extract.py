"""EXPLORATORY (RP+TX paper, lead 12-01; not preregistered). Extract the small end-of-run agent state that the RP+TX
paper's exploratory sections use from each run's dump_end.pt (about 20 MB each), so the paper package can ship it.
No new runs: dump_end.pt is the final state each main-block / TX run already wrote.

  python rp_endstate_extract.py   -> runs/rp_endstate/<run>.csv

Per agent (one row each, the population alive at the run's last step):
  c, w      : window genes hebb2[1,1,5] and hebb2[1,2,5], RAW (sim2 clamps c to [0, 20], w to [0, 10] when used)
  q0..qK    : the window buffer's cue per slot (rwq; sign = plant type of the cell: + type 0, - type 1)
  m0..mK    : the window buffer's eat-decision flag per slot (rwm; 1 = the agent chose to eat that step)
  K = 20 for gene-window arms (EVO, TX); HAND's buffer is only rw_hi + 1 slots long (K = 3 at S, 10 at M).
Slot i is the eat decision i think-steps before the last step (slot 0 = the last step).
"""
import csv
import os

import torch

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs", "j2live")
OUT = os.path.join(os.path.dirname(D), "rp_endstate")
RUNS = [f"rp{a}d{d}_rp{k}" for a in ("HAND", "EVO", "TX") for d in "SM" for k in range(2, 22)]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for r in RUNS:
        p = os.path.join(D, r, "dump_end.pt")
        A = torch.load(p, map_location="cpu", weights_only=False)["A"]
        c, w = A["hebb2"][:, 1, 1, 5].double(), A["hebb2"][:, 1, 2, 5].double()
        q, m = A["rwq"].double(), A["rwm"].double()
        with open(os.path.join(OUT, r + ".csv"), "w", newline="") as f:
            wr = csv.writer(f)
            k = q.shape[1]
            wr.writerow(["c", "w"] + [f"q{i}" for i in range(k)] + [f"m{i}" for i in range(k)])
            for j in range(c.shape[0]):
                wr.writerow([f"{c[j]:.6f}", f"{w[j]:.6f}"] + [f"{x:.4f}" for x in q[j].tolist()] +
                            [int(x) for x in m[j].tolist()])
        print(r, c.shape[0])
