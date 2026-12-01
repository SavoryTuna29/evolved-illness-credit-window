# Exp RP-TX: does the evolved window position, transplanted alone, lower illness? (prereg, 12-01)

Status: FROZEN when the sha256 of this file and of `tx_score.py` is committed in
`designs/expRPTX_window_transplant.sha256`, before any TX run is queued.

## 1. Question and motivation
In Exp RP (main block, `designs/expRP_RESULTS.md`), freely evolving credit windows settled 2–3 buffer slots earlier than
the hand window:

| Delay | Evolved slots | Hand slots |
|---|---|---|
| S | 0..2 | 1..3 |
| M | 2..7 | 5..10 |

EVO populations had fewer illness onsets than HAND.

| Delay | EVO/HAND illness | Source |
|---|---|---|
| M | 0.896 [0.851, 0.945] | Disclosed deviation only. RP-4 itself was **not met as frozen** (missing data). |
| S | 0.95 | Ratio of the frozen scorer's means |

Exploratory analysis of those logs (not preregistered) showed three things.
- **Delay M:** the toxic share of bites was about 7% lower, a selectivity gain.
- **Delay S:** the toxic-share CI [0.97, 1.01] includes 1. So at S the data cannot separate eating less from a
  selectivity gain as large as the whole illness gain.
- **Population size:** EVO populations were 8–14% smaller.

**EVO differs from HAND in more than window position.** Its window varies between agents, and it co-adapts with the
other traits while the window itself moves. This experiment asks whether the position alone, fixed and identical in
every agent, reproduces the illness drop. TX keeps co-evolution of every other trait; what it removes is window
heterogeneity and window movement.

## 2. G25 related-work check (12-01)
**Searches (3):**
- eligibility-trace windows mismatched to the reward delay;
- delay learning in taste aversion with evolving agents;
- evolved versus hand-designed plasticity with fixed-parameter controls.

**Top 3, read in full:**
1. Daley, Machado and White, "Demystifying the Recency Heuristic in TD Learning" (arXiv 2406.12284).
   - Shows theoretically that non-recent (delayed-pulse) credit can diverge (Counterexample 4.1); recency-respecting
     returns are the convex ones.
   - No experiment credits a lag mismatched to the true delay, and none credits recent non-causal events.
   - Nothing is evolved.
2. Ralambomihanta et al., "Learning From the Past with Cascading Eligibility Traces" (arXiv 2506.14598).
   - Delay-matched kernels beat exponential traces as delays grow.
   - Mismatched windows are never tested.
   - No evolution, no transplant.
3. "Competition between memories for reactivation as a mechanism for long-delay credit assignment" (bioRxiv
   2025.11.08.687292).
   - In taste aversion, a non-causal intervening taste takes credit from the causal one (overshadowing).
   - By that logic, crediting recent non-causal events should hurt.
   - No fitness comparison, no evolution.

**Result:** none evolves a credit window or tests a transplanted evolved window. Paper 3 argues against TX helping.

## 3. Design
- **New arms (`j2live.py`, commit e594c26):** `rpTXdS` and `rpTXdM`, identical to `rpHANDd{S,M}` except that the
  credited buffer slots are fixed:

  | Arm | Window centre c | Half-width w | Credited slots |
  |---|---|---|---|
  | rpTXdS | 1 | 1 | 0..2 |
  | rpTXdM | 4.5 | 2.5 | 2..7 |

  - **What a slot holds:** slot i holds the *eat decision* taken i steps before the illness signal is read. This can
    include attempts that took nothing.
  - **Slot = delay:** this was checked from `sim2.py` (see section 9).
  - **Mutation:** the window loci are not mutable. Every other heritable trait evolves as in HAND.
  - **Unchanged:** delay range, toxin cost at the bite, K 0, 100 generations, `--steps 40000`.
- **Seeds:** tags `_rp2`–`_rp21`, the same as the RP main block. Seed = crc32 of "j2live|1.4|tag", the same for every
  arm. The window founders use their own generator (seed + 7177), so world RNG streams are identical to HAND.
- **Comparator:** main-block `rpHANDd{S,M}` (efa4cff), reused. Each TX tag runs on the host that ran its HAND:

  | Tags | Host |
  |---|---|
  | 2–14 | amd-1 |
  | 15–21 | amd-2 |

  The two hosts are one determinism class.
  - intel-1 is another class, so it is **not used**.
  - cpu3 is excluded (class rule).
- **Determinism gate (TX-G):** three HAND runs are rerun first at the TX commit, written with the suffix `_txrepro`:
  - `rpHANDdM_rp2` and `rpHANDdS_rp2` on amd-1;
  - `rpHANDdM_rp15` on amd-2.

  All three must have log.csv and diag.csv byte-identical to the main block. **If the gate fails, TX is not scored**;
  I come back to the lead.
- **Unit tests (`test_tx.py`, amd-1, e594c26; all PASS):**
  1. The mask credits exactly 0..2, 2..7, 1..3 and 5..10.
  2. TX's wc and ww stay fixed with sd 0.
  3. HAND at this commit is byte-identical to efa4cff at S and M (400 steps).
  4. TX and HAND diverge by t = 400.
- **Jobs:** 43 in total (3 gate reruns, then 40 TX runs), `--worlds 1 --gens 100 --steps 40000 --cost-h 1 --diag 1`,
  within the current caps.

## 4. Measures (frozen in `tx_score.py`)
- **Window:** the last 5 generations of each run. A 200-step log row counts when its interval *ends* inside the window.
  This deliberately changes `rp_score.tox()`'s "starts inside" rule, which gave NaN for `rpHANDdM_rp16`. It applies to
  every run, HAND included, so HAND numbers differ slightly from the RP verdict table.
- **Onset-steps, not toxic bites:**
  - `ill` is the share of agent-steps with an illness signal (`illnow > 0`), which is what the learner receives.
  - Two toxic bites that come due on the same step count once. The undercount is roughly the onset rate itself: about
    6% at S and 9% at M (analytic; red-team 12-01).
  - The undercount is larger for the arm with more onsets, so it biases TX/HAND ratios **toward 1**. That makes it
    conservative for a reduction.
- **Statistics per run** (diag rows of both agent groups summed):
  - `ill`: onset-steps per agent-step;
  - `sel` (selectivity): P(onset | toxic encounter) / P(bite | good encounter);
  - `tox_share`: onset-steps / (good bites + onset-steps);
  - `enc_tox`, `enc_good`: encounters per agent-step (manipulation check);
  - `n`: mean population size;
  - `bites`: all bites per agent-step.
- **Pairs:** tag k counts when both runs finished with n_end ≥ 50. A pair with any NaN statistic is dropped from every
  measure at that delay, so there is one pair set per delay.
- **Ratio:** ratio of means TX/HAND, with a 10,000-draw paired bootstrap over tags (rng seed 0). Fewer than 15 pairs
  makes a comparison unscorable. The exploratory `rp_explore.py` used a mean of per-tag ratios; the two estimators are
  close but not identical.

## 5. Predictions (final probabilities)
TX-1 is the primary prediction. TX-2 to TX-6 are secondary and are reported without multiple-comparison correction.

| ID | Prediction | P |
|---|---|---|
| TX-G | Gate: all three HAND reruns byte-identical | 0.95 |
| TX-0 | TX survivors ≥ 18/20 at both S and M | 0.85 |
| **TX-1** | **Illness (onset-steps) TX/HAND at M: CI upper < 1** | **0.50** |
| TX-2 | Illness TX/HAND at S: CI upper < 1 | 0.35 |
| TX-3 | Selectivity `sel` TX/HAND at M: CI upper < 1 | 0.45 |
| TX-3S | Selectivity `sel` TX/HAND at S: CI upper < 1 | 0.25 |
| TX-4 | Population n TX/HAND at M: CI upper < 1 | 0.40 |
| TX-5 | Exposure unchanged: encounter ratios (toxic and good, S and M) all have 95% CI within [0.98, 1.02] | 0.85 |
| TX-6 | Recovery of the EVO gain at M, (HAND − TX)/(HAND − EVO) over paired tags with main-block `rpEVOdM`: mean ≥ 0.5 and CI lower > 0 | 0.35 |

**TX-6 details:**
- It is unscorable if HAND − EVO ≤ 0 in any bootstrap resample.
- It stands in for a direct TX vs EVO comparison.

**Reasons for these probabilities:**
- The EVO gain at M is consistent across tags, which argues for TX-1.
- Two things argue against:
  - overshadowing (G25 paper 3);
  - the possibility that the gain depends on window heterogeneity or a moving window.
- At S, the selectivity evidence is null, so S effects are less likely to transfer.

## 6. Interpretation rules (fixed now)
**Illness ratio at M (TX-1), and the same rule at S (TX-2):**

| 95% CI of TX/HAND | Reading |
|---|---|
| Upper < 1 | Reduction: position alone lowers illness |
| Lower > 1 | Harmful: the transplanted position raises illness |
| Lower > 0.95 (and upper ≥ 1) | Does not reproduce: any effect is smaller than about half of EVO's |
| Otherwise | Inconclusive |

**Mechanism when TX-1 holds:**
- **TX-3 holds:** the reduction includes a selectivity gain.
- **TX-3 fails:** the reduction comes through intake only.
- These readings require TX-5 (unchanged exposure). Without TX-5, the mechanism is reported as unresolved.

**Other rules:**
- "Does not reproduce" means the EVO gain needs window heterogeneity or a moving, co-adapting window; that is a separate
  follow-up. It does **not** mean co-evolution of the other traits, because TX keeps those.
- **TX-6** is the effect size: how much of the EVO gain position alone reproduces.
- **TX-4:** lower illness together with a smaller population is reported as a cost, not as a fitness gain.

## 7. Deviations and stopping
- **Crash:** a run that does not finish cleanly. Crashes are retried from the start on the same host; only clean
  finishes count, and every retry is disclosed.
- **Extinction:** n_end < 50 is an outcome (TX-0), not a failure.
- **Stop and come back to the lead if:**
  - TX-G fails;
  - any run still crashes after 2 retries;
  - more than 2 TX runs at one delay go extinct (TX-0 would then fail, and pairs would fall toward the 15-pair floor).
- **Any analysis not listed here** is exploratory and labelled so.

## 8. Red-team (pre-freeze, 12-01)
- **Reviewer:** a read-only independent reviewer in a separate session. Report: `reviews/prereg_redteam_TX.md`.
- **Result:** 3 MAJOR, 6 MINOR, 2 NIT. Every finding was checked against the code before the response in section 9.

## 9. Red-team findings and responses
1. **MAJOR, the `pos`-group filter mixes world-level `ill` with one group's bites.**
   - Verified as code.
   - Its effect on these data is nil: the neg group has 0 agent-steps in all 204 RP-arm diag files.
   - Fixed anyway: both groups are summed.
2. **MAJOR, an onset is not a toxic bite.**
   - Verified: `illnow` sums toxin due in the same step and is counted once.
   - Fixed: the measure is renamed onset-steps, and the direction and size of the bias are stated (section 4).
   - The selectivity measure TX-3 uses the same onset-steps and carries the same caveat.
3. **MAJOR, the TX-1 failure rule overclaimed.** Fixed: three-way reading with a 0.95 margin, a harmful branch, and the
   co-evolution wording corrected (section 6).
4. **MINOR, the motivation overread the exploratory results.** Fixed: S-delay wording softened, the M figure labelled as
   a disclosed deviation with RP-4 not met as frozen (section 1).
5. **MINOR, estimator differences and per-measure pair sets.** Fixed: one pair set per delay, and the estimator
   difference stated.
6. **MINOR, selectivity measure and manipulation check.** Fixed: `sel` = P(onset | toxic encounter) / P(bite | good
   encounter) at both delays (TX-3, TX-3S), and encounter ratios as TX-5. TX-6 stands in for TX vs EVO.
7. **MINOR, TX-6 denominator.** Fixed: unscorable if any resample has HAND − EVO ≤ 0.
8. **MINOR, the gate covered M only.** Fixed: `rpHANDdS_rp2` rerun added.
9. **MINOR, no multiple-comparison policy.** Fixed: TX-1 is primary; the rest are secondary and uncorrected.
10. **NIT, the stop rule did not line up with TX-0, and "fail" was undefined.** Fixed (section 7).
11. **NIT, slots hold eat decisions, not realised bites.** Fixed in section 3's wording.

**Checks that passed**, verified by the reviewer and consistent with my reading:
- slot index = delay;
- TX pairing (separate founder RNG, no extra RNG draws, a uniform window so no float32 summation-order effect);
- diag and log rows aligned.
