# Reproduction package: evolved and transplanted credit windows

Authors: Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
Companion to `../paper.md`. Everything here is CC BY 4.0 (see `../LICENSE`).

## Contents
- `sim/`: the simulator at the addendum commit (fed822f); its `j2live.py` is the Exp RP-TX version plus 7 lines
  defining the addendum arms. `j2live.py` is the evolution run (arms `rp*`), `sim2.py` the world and
  agent model; the remaining files are its dependencies. `sim/archive/` holds the founder population.
- `data/j2live/<run>/`: `log.csv` (population means every 200 steps, including the window genes `wc`, `wc_sd`, `ww`,
  `ww_sd` and the illness onset-step rate `ill`), `diag.csv` (encounters and bites per plant type every 200 steps) and
  `config.json` (full configuration, seed, runtime). Runs:
  - `rp{HAND,WIDE,EVO,EVOfar,EVOshuf}d{S,M}_rp{2..21}`: Exp RP main block (200 runs);
  - `rp{HAND,WIDE}dM_rpp{0,1}`: Exp RP pilot (premise check);
  - `rpTXd{S,M}_rp{2..21}`: Exp RP-TX (40 runs);
  - `rpHANDd{M,S}_rp{2,15}_txrepro`: the Exp RP-TX determinism gate (3 runs);
  - addendum A (§11.1): `rp{HAND,EVO,TX}d{S,M}o_rp{2..21}` (120 runs, cost deferred to illness onset);
  - addendum B (§11.2): `rpP{15,25,35,55,65}dM_rp{2..21}` (100 runs, first class), and `rpP{15,25,35,55,65}dM`,
    `rpTXdM`, `rpHANDdM` at `_rp{22..41}` (140 runs, intel-1 class);
  - `*_rparepro`: the addenda determinism gate (4 runs).
  The last row of each `log.csv` is written when the run stops, at an arbitrary step; the other rows are every 200
  steps.
- `data/rp_endstate/<run>.csv`: for HAND, EVO and TX runs, one row per agent alive at the end: window genes `c`, `w`
  (raw; clamped when used) and the window buffer, `q*` (plant-type cue per slot) and `m*` (eat decision per slot).
  Extracted by `analysis/rp_endstate_extract.py` from the runs' final-state dumps, which are not shipped.
- `frozen_scorers/`: `rp_score.py`, `tx_score.py` and `rpa_score.py` (addenda), byte-identical to the versions hashed at registration.
- `analysis/`: post-scoring scripts. `rp_score_dev_rp4.py` and `rp4_imputation_check.py` (RP-4 deviation),
  `rp_explore.py` (exploratory, after Exp RP scoring), `rp_paper_explore.py` (exploratory, after Exp RP-TX scoring),
  `rp_endstate_extract.py`, and the unit tests `test_rp.py`, `test_tx.py` and `test_rpa.py` (these need the research repository's git
  history and are included for reference).
- `reproduce_numbers.py`: prints every number in the paper (labels in square brackets in the text) and writes
  `numbers.json`. Needs only numpy. `numbers.txt` is its saved output.
- `make_figures.py`: Figures 1–2 from `numbers.json` (matplotlib).
