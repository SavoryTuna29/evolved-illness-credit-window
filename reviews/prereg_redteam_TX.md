I found two scorer bugs that would bias the results, plus an interpretation rule that overclaims. The paired design and the slot-index claim both check out against the code.

**Findings**

1. **MAJOR: the `pos` filter mixes measures from different groups.** `tx_score.py:52-58` keeps only the diag rows where `grp == "pos"` (H ≥ 0). But `ill` is the whole world's onset rate: `j2live.py:392-393` accumulates `sl_ill` over every agent in the world, and `:303-304` writes it to the log. So `bt = ill × n_agent_steps(pos)` puts every agent's illness on the H ≥ 0 agents, while `bg` (good bites) counts H ≥ 0 agents only (`j2live.py:344-352`). H evolves under M_BASE, so if TX and HAND end up with different shares of H < 0 agents, `tox_share` and `bites` are biased. `rp_explore.py:36` has the same bug, so the motivating table inherits it. *Fix:* sum the neg and pos rows for `st` and `bg`, which matches the world-level `ill`. Re-run `rp_explore` the same way.

2. **MAJOR: an illness onset is not the same as a toxic bite.** Each toxic bite's toxin is added into slot `(t + dly) % 21` (`sim2.py:1954-1956`). Two toxic bites that come due on the same step merge into one `illnow` value (`:1979`), and the readout counts `illnow > 0` once (`j2live.py:392`). Delays are drawn independently and uniformly, so the share of toxic bites that collide is roughly the toxic-bite rate per agent-step: about 9% at M and about 6% at S. That is my analytic estimate (unverified empirically), and spatial clustering of bites would push it higher. The undercount grows with the rate, so it pulls TX/HAND ratios toward 1, and it distorts `tox_share` (TX-3). Onsets that fall after an agent dies are lost too. *Fix:* drop the "= toxic bites" claim from §4 and the scorer docstring. Call the measure "onset-steps", which is what the learner actually receives, and note the bias. Otherwise TX-3 needs a true toxic-bite counter, which would mean re-running HAND.

3. **MAJOR: the rule for a failed TX-1 overclaims.** §6 reads "CI upper ≥ 1" as "position alone is not sufficient." A CI that includes both 1 and the EVO effect (about 0.90) is inconclusive, not a negative. There is also no rule for TX being worse than HAND (lower CI > 1). And "needs … co-evolution" can't be what TX rules out, because TX keeps co-evolution of every other trait (`j2live.py:172`); what TX lacks is heterogeneity and co-adaptation with a *moving* window. *Fix:* use a three-way rule with a margin. Upper < 1 means a reduction. CI excluding 0.95 from below (lower > 0.95) means "does not reproduce." CI covering both means inconclusive. Lower > 1 means harmful. Reword the reasons to match.

4. **MINOR: the motivation overreads the exploratory results.**
   - At S, `tox_share` is 0.991 [0.968, 1.013] (`expRP_RESULTS.md:84`). That CI can't rule out a selectivity gain as large as the whole roughly 3–5% illness gain, so "mostly eat less" goes beyond the data.
   - The 0.90 at M (§1, line 15) comes from the disclosed RP-4 deviation. RP-4 was "not met as frozen", and the prereg should say so.
   - The prereg says 0.95 at S, but the results file says the S drop is "about 3%" (`expRP_RESULTS.md:89`). The two use different estimators and windows.

   *Fix:* label these numbers and soften the wording.

5. **MINOR: the TX vs HAND numbers won't be comparable to the motivating ones.** `tx_score.boot_ratio` uses a ratio of means; `rp_explore.boot` uses a mean of per-tag ratios. Also, each measure drops NaN pairs separately (`tx_score.py:65`), so pair sets can differ between measures. *Fix:* say so in §4, and use the same pair set for all four measures.

6. **MINOR: TX-3 isn't a clean selectivity measure, and some comparisons are missing.**
   - `tox_share` is a ratio of bites, so it moves with the encounter mix. The EVO check of encounter rates is not registered for TX.
   - Nothing is registered for TX-3 at S, and there is no direct TX vs EVO comparison.

   *Fix:* register encounter-rate ratios as a manipulation check, and P(bite|toxic)/P(bite|good) as the selectivity measure, at both delays. TX-6 can stand in for TX vs EVO, but say so.

7. **MINOR: TX-6 has no guard on its denominator.** `tx_score.py:104` divides by HAND − EVO in each resample. The risk is low: the RP-4 deviation CI [0.851, 0.945] keeps the gap away from 0. But `stats()` uses a new window, so that isn't guaranteed. *Fix:* make TX-6 unscorable if the HAND − EVO CI includes 0 or any resampled denominator is ≤ 0.

8. **MINOR: the determinism gate checks M only.** It reruns M twice (`tx_score.py:21`), and `test_tx` test 3 compares S at 400 steps only. *Fix:* add one S rerun, e.g. `rpHANDdS_rp2`.

9. **MINOR: no multiple-comparison policy.** Six predictions, one primary. *Fix:* label TX-2 to TX-6 as secondary with no correction, or apply Holm.

10. **NIT: the stopping rule doesn't line up with TX-0.** "More than 4 fail outright" (§7) can be met while TX-0 (at least 18/20 per delay) already fails. "Fail" should also say whether it means a crash or extinction (n_end < 50).

11. **NIT: the buffer holds eat decisions, not realised bites.** `rwm` stores `out[:,5] > 0` (`sim2.py:1373`), so "credited bites" includes attempts on empty cells. Reword the slot claim accordingly.

**Checks that passed**
- **Slot index = delay.** `_rw_update` runs at the start of `_think` (`sim2.py:1273`), before the push (`:1371-1373`). `illnow` is set at the end of step s, after eating (`:1974-1979`), and read in the think step of s+1, where slot 0 is the decision from step s. A bite at s − d therefore sits in slot d. For the transplanted windows, |i − 1| ≤ 1 gives slots 0..2, and |i − 4.5| ≤ 2.5 gives 2..7. These match the EVO means (c 0.11, w 2.36 and c 4.65, w 2.98).
- **Pairing.** Seeds come from `crc32` of the tag (`j2live.py:238`). The WIN0 draws use their own generator, seeded with seed + 7177 (`:258`), and never touch `g` or `g2`. The window loci are read only at `sim2.py:778-779`. All TX agents share one window, so the summed slice has no extra zero slots and the float32 summation order caveat (`:781-784`) doesn't apply. `test_rp` test 1 (FIX == HAND, byte-identical) shows the gene-window code path changes nothing else, though only over 400 steps.
- **Diag/log alignment.** Both are written in the same iteration with `t1 == t`, covering the 200 steps before. That is correct.

**Verdict**

The design is basically sound. The pairing is real, the gene-window path is shown to be inert apart from which slots are credited, and the slot-index claim is right. Two things should block the freeze. First, the scorer's `pos` filter combines a world-level illness rate with one group's bites (finding 1). Second, the claim that onsets equal toxic bites is false and biases ratios toward 1 (finding 2). Both also affect the exploratory numbers that motivate the experiment. The interpretation rules also need a three-way, margin-based reading so that a non-significant TX-1 isn't reported as "position is not sufficient." After fixes 1–3 and the minor clarifications, it is fit to freeze.
