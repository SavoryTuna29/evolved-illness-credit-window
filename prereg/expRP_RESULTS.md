# Exp RP: main-block results (scored 12-01, 4:45 am)

The prereg (`expRP_evolved_credit_window.md`) and the scorer (`rp_score.py`) were frozen at efa4cff. Their hashes were
checked just before scoring, and both are OK.

## Block
- **Runs:** 200/200 finished; 0 failed and 0 missing.
- **Hosts and commit:** tags `_rp2`–`_rp14` ran on amd-1 and `_rp15`–`_rp21` on amd-2, with every arm of a tag on
  one host. Every launch was at commit efa4cff.
- **Incident 1 (2:19 am):** re-enabling cpu3 crashed the pool with a KeyError (fix ca4a32c, which changes the scheduler
  only). 7 running jobs were killed:
  - amd-1: rp9 and rp10, HAND and EVO, delay S;
  - amd-2: rp20 HANDdS, EVOdS and HANDdM.
  They were rerun from the start. None had left output, and every rerun finished between 2:34 and 3:03 am.
- **Incident 2 (3:58 am):** amd-1's SSH sessions reset. The 6 orphaned remote runs were killed at about 4:00 am, and
  one retry was killed along with them. All 7 were rerun and finished between 4:22 and 4:40 am:
  - rp13 HANDdS and EVOdS;
  - rp14 HANDdS, EVOdS, HANDdM, EVOdM and EVOshufdM.
  Only these clean reruns were scored.
- **amd-2 drop:** amd-2 briefly dropped off the network (about 3:50 am) after all 70 of its runs had finished, so
  nothing was lost.

## Verdicts (frozen scorer)
| ID | Prediction | P | Result | Verdict |
|---|---|---|---|---|
| RP-0 | HAND survivors ≥ 18 at S and M | 0.85 | 20/20 at both delays | **hit** |
| RP-W | WIDE survivors ≤ 2 | 0.85 | 0/20 at both delays | **hit** |
| RP-1 | EVO c_end(M) − c_end(S) > 0 | 0.70 | +4.55 [4.42, 4.67] | **hit** |
| RP-2 | c_end(M) CI includes 7.5 | 0.40 | 4.65 [4.53, 4.77] | **miss** |
| RP-3 | EVOshuf shows no delay tracking | 0.55 | 0/20 survive at both delays | **unscorable** (< 10) |
| RP-4 | EVO/HAND illness at M ≤ 1.2, CI upper < 1.5 | 0.45 | frozen: NaN (missing data). Disclosed deviation: 0.896 [0.851, 0.945] with the NaN pair dropped; imputation checks below | **not met as frozen (missing data)** |
| RP-5 | EVO w_end(M) − w_end(S) > 0 | 0.45 | +0.63 [0.49, 0.75] | **hit** |
| RP-6a | EVOfar survivors < EVO survivors at M | 0.70 | 0 vs 20 | **hit** |
| RP-6b | EVOfar c_end(M) CI upper < 12 | 0.30 | 0/20 survive | **unscorable** (< 10) |

**Count:** 5 hits (RP-0, RP-W, RP-1, RP-5, RP-6a), 1 miss (RP-2), 1 not met as frozen because of missing data (RP-4),
2 unscorable (RP-3, RP-6b). Decision (lead, 12-01): RP-4 is not counted as a hit.

## Disclosed deviation (RP-4)
- **Problem:** the frozen `tox()` returns NaN when no 200-step logging interval lies wholly inside a run's last 5
  generations. That happened in one run, `rpHANDdM_rp16`, where generations went from 94.4 to 100 in 375 steps.
- **Effect:** the other frozen statistics drop NaN values (`boot`), but RP-4's ratio of means does not. The frozen
  verdict is therefore False because of the NaN, not because of the data.
- **Status:** RP-4 is reported as not met as frozen (missing data), the same treatment paper 1 gave predictions
  that could not be scored as frozen. The numbers below are a disclosed deviation, not a verdict.
- **Recomputation:** `rp_score_dev_rp4.py` reruns RP-4 exactly as frozen with that pair dropped (n = 19), giving
  0.896 [0.851, 0.945]. It also passes when the missing HAND value is imputed instead: with the lowest HAND value, 0.896 [0.851, 0.944]; with 0, an impossible worst case, 0.937 [0.861, 1.058].
- **Record:** the frozen output stays in `runs/rp_score.json`; the deviation output is in `runs/rp_score_dev_rp4.json`.

## Descriptives (frozen scorer output; mean [95% bootstrap CI], 20 tags)
| Arm | Illness rate at S | Illness rate at M | c_end at S | c_end at M | w_end at S | w_end at M |
|---|---|---|---|---|---|---|
| HAND (window 1..3 / 5..10) | 0.0564 [0.0547, 0.0581] | 0.0921 [0.0890, 0.0949] (n = 19) | (2) | (7.5) | (1) | (2.5) |
| EVO | 0.0537 [0.0528, 0.0546] | 0.0819 [0.0787, 0.0853] | 0.11 [0.08, 0.13] | 4.65 [4.53, 4.77] | 2.36 [2.33, 2.39] | 2.98 [2.86, 3.10] |

WIDE, EVOfar and EVOshuf did not survive in any of the 20 tags at either delay.

## Reading
- **Direction tracks the delay.** Selection moves the window to the delay's side: the centre is about 4.5 slots later and
  the window wider at M than at S (RP-1 and RP-5).
- **Position does not match the hand window.** Evolved windows sit 2–3 slots earlier than the hand window:
  - delay S: slots 0..2 against the hand window's 1..3;
  - delay M: slots 2..7 against 5..10.
  So RP-2 misses, and its CI excludes 7.5 by a wide margin.
- **Illness is lower than HAND anyway**, by about 10% at M and about 5% at S. The hand-set window is not the optimum for
  this learner. Why an early-shifted, partly overlapping window does better is not tested here; it is a candidate
  question for a follow-up, which would need its own prereg.
- **Survival needs both conditions.** It needs founders that start near the delay (EVOfar dies out) and credit tied to
  the real bite sequence (EVOshuf dies out). Both controls were extinct in 20/20 tags, so the drift checks RP-3 and RP-6b
  cannot be scored.

## EXPLORATORY (lead, 12-01; not preregistered; existing logs only, no new runs)
Script `rp_explore.py`, output `runs/rp_explore.json`. Values are paired EVO/HAND ratios per tag over the last 5
generations, mean [95% bootstrap CI], 20 tags. Rows count when their 200-step interval *ends* inside the window, so
`rpHANDdM_rp16` has values here. "Toxic bites" here are illness **onset-steps** (agent-steps with an illness signal).
Two toxic bites coming due on the same step count once, so they undercount toxic bites by roughly the onset rate
(about 6–9%), more in the arm with more onsets. That biases EVO/HAND ratios toward 1 (red-team of Exp RP-TX, 12-01).
Only the `pos` diag group is used. It is the whole population in these runs: the `neg` group has 0 agent-steps.

| Measure (EVO/HAND) | Delay S | Delay M |
|---|---|---|
| Population n (density; area is fixed) | 0.921 [0.911, 0.932] | 0.860 [0.792, 0.933] |
| Encounters per agent-step, good / toxic | 1.000 / 1.001 (CIs within ±0.4%) | 1.001 / 0.999 (CIs within ±0.7%) |
| All bites per agent-step | 0.976 [0.973, 0.980] | 0.963 [0.956, 0.969] |
| P(bite given a good encounter) | 0.978 [0.976, 0.980] | 0.974 [0.970, 0.978] |
| P(bite given a toxic encounter) | 0.967 [0.944, 0.988] | 0.895 [0.858, 0.932] |
| Toxic share of bites | 0.991 [0.968, 1.013] | 0.929 [0.892, 0.965] |

**(a) Intake.** EVO agents eat somewhat less of everything: about 2–4% fewer bites, and about 2–3% fewer good bites per
good encounter.
- At S, the illness drop (about 3%) matches that general drop. The toxic share of bites does not change (CI includes 1),
  so there is no evidence of better discrimination at S.
- At M, toxic bites fall about 10% against about 3% for good bites, so the toxic share of bites falls about 7%
  [3, 11]. Eating less explains only part of the illness drop at M; the rest is more selective eating.

**(b) Population.** EVO populations are smaller: 8% smaller at S and 14% at M. Encounter rates and the good/toxic mix
per agent-step are unchanged, so density does not alter exposure. Lower illness does not translate into a larger
population. Fewer good bites is the likely cost, but this is not tested.

**(c) Delay structure.** sim2.py draws each toxic bite's onset delay uniformly from the delay range (`randint(lo, hi + 1)`).
- Onsets do not cluster early, so the earlier window cannot be catching an excess of early onsets.
- Buffer slot i holds the bite eaten i steps before the onset is seen, so slot = delay. This was read from the code
  (push order in `_rw_update` and the step loop) and is consistent with the FIX == HAND unit test.
- At S the evolved window credits causal slots 1–2 of 1–3 (2/3 of onsets) plus slot 0, which can never be causal.
- At M it credits causal slots 5–7 of 5–10 (1/2 of onsets) plus slots 2–4, which can never be causal.
- So the evolved window credits fewer causal bites than HAND and adds recent non-causal ones.
- **Untested hypothesis:** recent bites carry information because foraging is spatially autocorrelated (a recent bite
  is likely the same plant type as the causal one).

**Reading.** The illness advantage at S is mostly "eat less". At M a selectivity gain remains after that is allowed for.
Whether the window position causes it, or the other traits that co-evolved with it in the EVO runs, is what the
transplant (Exp RP-TX) tests.
