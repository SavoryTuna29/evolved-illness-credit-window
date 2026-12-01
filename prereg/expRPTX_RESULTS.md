# Exp RP-TX (fixed-window transplant): results

Prereg: `designs/expRPTX_window_transplant.md`, frozen at c36b92c before any TX run. The prereg and `tx_score.py` hashes were
checked OK after the block (`sha256sum -c designs/expRPTX_window_transplant.sha256`).
All runs were made at c36b92c on amd-1 (28) and amd-2 (15), one determinism class. intel-1 and cpu3 were not used.
Pool account: 43 submitted, 43 completed, 0 failed, 0 retries. There were no incidents and no deviations.
Scorer output: `runs/tx_score.json` (frozen `tx_score.py`, run unchanged).

## Verdicts

| ID | Prediction | P | Result | Verdict |
|---|---|---|---|---|
| TX-G | Gate: 3 HAND reruns byte-identical | 0.95 | 3/3 identical (log + diag) | hit |
| TX-0 | TX survivors ≥ 18 at S and M | 0.85 | 20/20, 20/20 | hit |
| **TX-1** | **ill TX/HAND at M, CI upper < 1** | **0.50** | **0.826 [0.793, 0.859]** | **hit; reading: reduction** |
| TX-2 | ill TX/HAND at S, CI upper < 1 | 0.35 | 0.880 [0.855, 0.907] | hit; reading: reduction |
| TX-3 | sel TX/HAND at M, CI upper < 1 | 0.45 | 0.843 [0.811, 0.877] | hit |
| TX-3S | sel TX/HAND at S, CI upper < 1 | 0.25 | 0.899 [0.871, 0.928] | hit |
| TX-4 | n TX/HAND at M, CI upper < 1 | 0.40 | 0.961 [0.924, 1.005] | miss |
| TX-5 | encounter ratios, CI within [0.98, 1.02] | 0.85 | tox S 1.003 [0.999, 1.007], M 1.005 [0.999, 1.010]; good S 0.998 [0.995, 1.001], M 0.996 [0.992, 1.001] | hit |
| TX-6 | recovery at M: mean ≥ 0.5, CI lower > 0 | 0.35 | 1.595 [1.251, 2.207] (gap HAND−EVO 0.0100 [0.0064, 0.0138]) | hit |

Count: 8 hits and 1 miss (TX-4); none unscorable. All 20 pairs were kept at both delays.
TX-1 is the primary prediction; the others are secondary and uncorrected.
The predicted probabilities sum to 4.95 hits against 8 observed, so the forecasts were conservative.

## Descriptives (paired, ratio of means, 20 tags)

| | S | M |
|---|---|---|
| ill (onset-steps / agent-steps), HAND | 0.0558 | 0.0918 |
| ill, TX | 0.0491 | 0.0758 |
| bites TX/HAND | 0.965 [0.962, 0.969] | 0.950 [0.944, 0.956] |
| toxic share of bites TX/HAND | 0.912 [0.886, 0.939] | 0.869 [0.838, 0.900] |
| n TX/HAND | 0.946 [0.933, 0.958] | 0.961 [0.924, 1.005] |

HAND values differ slightly from the RP main-block table (for example S 0.0558 against 0.0564) because this scorer uses the
"ends inside" window rule for every run (see the docstring of `tx_score.py`).

## Reading (per the prereg's interpretation rules)

- **Position alone reproduces the EVO illness gain.** HAND agents given EVO's evolved credit window, fixed and with no
  evolution, have about 17% fewer illness onset-steps at M and 12% fewer at S. Exposure is unchanged (TX-5), so the
  mechanism reading applies: TX-3 holds, so the reduction includes a selectivity gain (toxic-bite share falls more
  than total bites).
- **TX-6 over-recovers.** The fixed window reduces illness by more than EVO itself: 1.6× the EVO gain, with the CI
  lower bound at 1.25. The prereg only tested ≥ 0.5. The following is not tested here: EVO populations carry spread
  in the window genes and their window drifts (end c 4.65, w 2.98 at M, against the fixed 4.5/2.5), so a population
  that all uses the evolved window may outperform the evolving population that found it.
- **TX-4 miss.** At M the population is not significantly smaller (CI upper 1.005). By the prereg rule, no population
  cost of the transplant is shown at M. At S, outside the predictions, TX n is lower: 0.946 [0.933, 0.958]. That is
  descriptive only and has no verdict.
- **Caveat (from the prereg):** illness is measured in onset-steps, not toxic bites. It undercounts by about 6–9%,
  more in the arm with more onsets, which biases ratios toward 1. So the reductions are, if anything, conservative.
