# Exp RP addenda: pre-freeze red-team (independent agent, read-only copy, 12-01)

I've finished the review and found no edits needed to read anything further. **Verdict: freeze after fixes.** Two things block the freeze: a bug that can crash the frozen scorer, and B-1 (Addendum B's primary prediction) as written is easier to pass than its wording says.

I couldn't run Python in this sandbox, so `rpa_score.py` was not executed. Every finding below comes from reading the code and the run logs.

## MAJOR

**M1. The scorer crashes, losing every verdict, if either sweep block has fewer than 2 scorable positions.**
- In `sweep()`, `if len(sc) < 2: ... return` (`rpa_score.py:139-141`) comes before the loop that builds the `P{c}/HAND` and `P{c}/TX` ratios (`:151-155`).
- `score()` then reads `S["ill_P4.5/HAND_msi"]` for B-R1 and `S["ill_P5.5/TX_AMD"]` / `ill_P3.5/TX_AMD` for B-2/B-3 (`:189-191`). Those keys don't exist, so it raises `KeyError`.
- This fires whenever the intel-1 block isn't finished (all usable counts are 0), and B-intel-1 runs in parallel with A. So the A verdicts can't be produced until intel-1 completes.
- It also fires if heavy extinction leaves fewer than 2 positions. The prereg calls extinction "an outcome", so the frozen scorer must not crash on it.
- B-R1 is a plain TX/HAND pairwise contrast and shouldn't depend on the sweep's drop rule at all.
- Fix: compute the ratios before the early return, or outside `sweep()`.

**M2. The "near" set includes 3.5, which is not within one slot of 4.65.**
- The prereg defines "near" as within one slot of the evolved mean (`expRPA_addenda.md` §4), and the scorer hard-codes `NEAR = {3.5, 4.5, 5.5}` (`rpa_score.py:29`).
- 4.65 − 3.5 = 1.15, which is outside one slot even from the CI's upper end (4.77). Strictly, the set is {4.5, 5.5}.
- The §5 Reasons say they expect "a minimum near 3.5–4.5", so the set was widened toward the predicted outcome.
- Combined with M3 and M4, B-1 becomes much easier: a 3-position set out of at most 6 adjacent positions, with both neighbours of the prior favourite (4.5) included, makes the 80% share easy to reach.
- §6 is asymmetric too: an argmin at 2.5 counts as "best is earlier", but 3.5 counts as "holds".
- Fix: use {4.5, 5.5}, or keep the three-position set but word the claim as "within ~1.2 slots" and lower P to match.

**M3. B's illness measure isn't adjusted for exposure, and the paper's exposure check (TX-5) was dropped.**
- The paper relied on TX-5 (encounter ratios within [0.98, 1.02], `paper.md:213, 221`) to read lower `ill` as better credit assignment.
- In the sweep, population sizes differ a lot. In the smoke, P25 ends at n 296 (`rpaS_rpP25dM_rps0/log.csv`, last row), while main-block TX ends around 690.
- `ill` (onset-steps per agent-step) depends on encounters per agent, which depend on food per agent, i.e. on density.
- So argmin on raw `ill` mixes window position with population size. The same applies to A-1/A-6, since A-6 itself predicts n changes.
- `sel` is computed but used in no verdict, and `enc_tox` / `enc_good` aren't computed at all (`stats()` dropped them from `tx_score.stats`).
- Fix: carry the TX-5 encounter check forward for A-1 and for each sweep position, with a pre-stated rule for what happens if it fails. Or pre-register `sel`-argmin as a co-condition.

**M4. The drop rule and the c 1.5 exclusion together can remove the whole "earlier" side of the curve.**
- c 1.5 isn't run, and B-0b gives only a 0.40 chance that P25 has ≥18 usable runs.
- If 2.5 then falls below 15 usable runs or is dropped (`rpa_score.py:131-136`), B-1 stays scorable over {3.5 … 7.5}. Failing via "argmin at 2.5" becomes impossible, which is the very failure §6 names as informative.
- Extinction counts against no position: argmin is taken over survivors only.
- Fix: make B-1 unscorable (or record a separate outcome) if 2.5 is dropped. Also run P15 (0.8 min to extinction in the smoke) so its survival is reported rather than assumed. The exclusion rests on a single seed on intel-1, a different machine class from B-AMD (`rpa_smoke_pool.out`, "rpaS_rpP15dM_rps0 cpu on intel-1").

## MINOR

**m1. A-5 reuses main-block `rpEVOdM`, which nothing checks for reproducibility.**
- The determinism gate covers only HANDdM, HANDdS and TXdM (`rpa_score.py:30-31`), and unit test 3 covers the same three (`test_rpa.py:78`).
- EVO goes through the mutating window-gene path, which those arms don't exercise.
- Fix: add `rpEVOdM_rp2_rparepro` to the gate, or label A-5 conditional.

**m2. The three-way reading for A-1/A-2 isn't in the frozen scorer.** §6 says A-1/A-2 use the paper's three-way reading. `tx_score.py:133-139` implements it (`three()`), but `rpa_score.py` only outputs `x[2] < 1` (`:178-179`).

**m3. "Usable" in the scorer differs from the prereg's definition.**
- The prereg says usable means finished with n_end ≥ 50.
- `st()` also drops a run if any of `ill`, `sel`, `n` is NaN or `stats()` returns None (`:82-86`), and A-0, B-0 and the sweep counts all use `st()` (`:162, :128, :174`).
- So a run with NaN `sel` (no good bites in the window) counts as extinct and is removed from `ill` comparisons that don't need `sel`.
- `tx_score` kept one pair set per delay across all measures; `rpa_score` pairs per contrast. That's defensible, but the prereg should say so.

**m4. Deferred cost leaves `ill` a measure of illness signals, not toxic bites, and the gap varies with the arm.**
- What I checked is clean:
  - `st_cost_now` changes only the energy path (`sim2.py:1950-1952, 1978-1985`).
  - The learner uses only `illnow > 0` (`sim2.py:795`); `rlast` is unused under `rpe_trace="rw"` (`sim2.py:1272`).
  - The window buffer `rwm` is separate from the toxin-debt buffer `illbuf`.
  - os_li bookkeeping is inert because the K locus isn't mutated (`j2live.py:158`, `M_OS[1:]`).
- But under deferred cost `illnow = min(due, E)`, so an onset hitting an agent at E = 0 is never counted or learned from.
- Pending debts of agents that die are dropped in both modes, and how often that happens depends on death rates, which differ between arms and cost modes. HANDo/HAND (descriptive) and A-6 are most exposed.
- Under deferred cost, toxic bites raise `in_plant`, so diag's `bite*_tox` now counts them (`j2live.py:349`). A toxic-bite cross-check is available for A only and is worth pre-registering as a descriptive.

**m5. The "about 3× larger populations" justification isn't a like-for-like comparison.**
- The smoke ran no cost-at-bite HAND/EVO/TX arms. The 3× seems to compare HANDdMo/TXdMo (~1040) with P25/P65 (296/360): different arms, on different hosts.
- HANDdMo at generation 30 (1032) vs main HAND at generation 100 (~600–740) is not 3×.

**m6. The width held fixed in the sweep is not the evolved width.** The evolved half-width at M is 2.98 (`paper.md:178`), but the sweep holds w = 2.5. §6 says the sweep says nothing about width; it should also say B compares a w 2.5 curve against an evolved mean taken at w ≈ 3.

## NIT

- `json.dump` writes NaN, which isn't valid JSON. This is inherited from `tx_score.py`.
- `gate()` and `stats()` raise on missing files (e.g. `diag.csv`) instead of returning False/None.
- In the bootstrap, a tied argmin goes to the earliest position. This is negligible with continuous `ill`.
- The `u` lambda (`:175`) is convoluted: it is `sum(bool(st(POS[c]+k)) for k in TA)`.
- `j2live.py:177` says rpP covers "c in 1.5..6.5", but rpP15 is defined and never run. Mark it as smoke-only.
- I couldn't verify "no simulator change at e41a1ec" or the commit hashes: this copy isn't a git repo.

## Checked and correct

- `stats()` matches `tx_score.stats` for `ill`, `sel` and `n` (window rule, diag summed over both groups, onset-steps).
- `win_end` matches `rp_score.win_end`.
- The bootstrap is seed 0, 10,000 draws, percentile CIs.
- The argmin bootstrap resamples tags jointly across positions.
- Key names match between `ratio()` and the verdicts.
- The "o" and rpP arms differ from their base arms only as stated (`j2live.py:178-181`; `test_rpa.py` test 2).
- The slot mapping is 0..5 / 1..6 / 3..8 / 4..9 for c 2.5 / 3.5 / 5.5 / 6.5.
- The seed doesn't depend on the arm (`j2live.py:245`), and window founders use their own RNG (`:265`), so pairing holds.
- Host pinning by tag is consistent, and the intel-1 tags (_rp22–_rp41) don't collide with existing tags.
- The smoke figures in the prereg match `rpa_smoke_pool.out` and the run logs.

**Verdict: freeze after fixes.** Must fix: M1 (crash), M2 (near set), and M3/M4 (add the exposure check, and handle 2.5 being dropped / run P15). The rest can be handled with disclosures.
