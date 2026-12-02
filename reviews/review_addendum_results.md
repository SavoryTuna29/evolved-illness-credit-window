I'd **publish after fixes**. All the numbers check out. The problems are wording in the title, abstract and §11.2, plus one gap in the reproduction package.

**What I checked.** `reproduce_numbers.py` ran cleanly and its output is byte-identical to the shipped `numbers.txt`. `MANIFEST.sha256` passes for all 2,013 files, and the hash of `rpa_score.py` matches its registration. All 611 run directories are present (247 from v1 plus 364 new). Every bracketed `A.` label in §11 exists and matches the text after rounding. That includes both illness-by-centre tables, the population rows, the bootstrap shares (12%, 87%, 24%, 3%, 97%), the survivor counts (4/18 first class, 8/17 intel-1), and the "330 earlier numbers" (335 non-`A.` labels minus the 5 new `C.` labels). The schedule log agrees on timing and runs: first job at 14:30:49 (23 s after the 14:30:26 freeze), 364 starts and 364 "done", "failed 0", and the 239/50/75 split across the three commits. The privacy scan of paths, hostnames and configs found nothing beyond `msi` (see N4).

**Verdicts (Q4).** Every verdict follows the frozen rules. 11 of 19 hit: A-G, A-0, A-1, A-1x, A-2, A-3, A-4, A-5, B-0, B-0b and B-R1. The 19 stated probabilities sum to 6.45 + 3.75 = 10.2. The tally and the "10.2 expected" are both correct.
- A-1 and A-2 read as "reduction" under the three-way rule.
- A-1x needs all four encounter CIs inside [0.98, 1.02], and they are.
- A-5 is a hit: its CI [0.43, 0.88] lies inside [−1, 1].
- B-1 fails both conditions, and the "argmin ≤ 3.5" reading is the right one.
- B-1s agrees with B-1, so the confound rule doesn't trigger.

## MAJOR

**M1. The shipped simulator can't run any addendum arm.** `repro/sim/j2live.py` defines `rpTXd{S,M}` but no `rpP*dM` and no `rp*d{S,M}o` arms (grep finds none). The design says these were added at e41a1ec. §10 and `repro/README.md` still describe the simulator as "at the Exp RP-TX commit". §11 also says `j2live.py` is byte-identical across the three addendum commits, which is not true of the shipped file. The numbers still reproduce from the logs, but none of the 364 addendum runs can be regenerated from the package.
- Fix: ship `j2live.py` at fed822f. If it differs from v1's only by added arms, say so and confirm the gate covers it.
- If you don't ship it, add to §10: "The shipped `j2live.py` is the Exp RP-TX version; the addendum arms (`rp*o`, `rpP*`) are defined in the fed822f version, which is not included."

**M2. The title now understates a population cost (Q2).** "Lowers illness without enlarging populations" is literally true. But with the deferred cost (paper 1's main condition), transplant populations are 6% smaller at M and 8% smaller at S. v1 already had them 5% smaller at S. Across the four cells where both conditions were run, populations are smaller in three and unchanged in one. "Without enlarging" reads as "unchanged".
- Suggested title: "…and fixing that earlier position lowers illness but not population size, which stays the same or falls: two pre-registered simulation experiments and an addendum".

## MINOR

**m1. The abstract bullet gives the good news first and leaves out three misses.**
- It never says the primary B prediction (B-1) missed.
- It drops A-7: v1's EVO-below-HAND observation does not carry over (1.023 [0.994, 1.053]), and EVOo is in fact *less* selective (sel 1.049 [1.018, 1.080]).
- It gives only the M population cost and omits S (−8%).
- Suggested replacement for the bullet's last sentences: "…lowers illness, by 9% at M and 10% at S, with encounters unchanged, but its populations are now *smaller* (6% at M, 8% at S; the prediction of a larger population missed), and evolving windows no longer show less illness than the hand window. (B) … puts the illness minimum at centre 3.5, not at the transplanted 4.5 (the primary prediction missed), in both classes; in the primary class 3.5 and 5.5 are not distinguishable from 4.5…"
- "The transplant's 17% reduction replicates" should read "replicates (20% on intel-1, new seeds)".

**m2. §11.2's "evolution moving toward an earlier optimum" overreaches (Q3).** The 3.5 minimum is an *illness* minimum at a fixed half-width of 2.5. Evolution selects on fitness, and the paper itself shows illness is not fitness: in this same sweep, population peaks at 5.5. The evolved half-width is also 2.98, not 2.5.
- Replace with: "The evolved centre was still falling at generation 100 (§6.3), toward the illness minimum of this w = 2.5 sweep. Whether it would reach that point is untested, and selection need not minimise illness: population peaked at 5.5."
- Also change "near, but not at, the illness minimum" to "near the illness minimum. The point minimum was one slot earlier, at 3.5, but 3.5 and 4.5 differed detectably only in intel-1."

**m3. The version header and epistemic box are stale for v2.**
- "Version: v1" should become "v2, 2026-12-01: v1 plus the pre-registered addendum (§11)".
- "Only the two scorers' registered hashes can be checked" should say three (`C.sha256_matches_registration.rpa_score.py`).
- "Both experiments were pre-registered … two delays … one determinism class" should mention the addendum.

**m4. The "9–10% against 12–17%" comparison is unlabelled.** It compares across conditions without a pre-registered test, and the baseline illness also differs (HANDo/HAND 1.59 at M). Add "(descriptive, not pre-registered; baseline illness is 1.2–1.6× higher under deferred cost)".

## NIT

- **N1.** The illness-by-centre table says "tags where every position survived". It should be "every scorable position (2.5–7.5) entered", since 1.5 was dropped. The survival sentence should also give intel-1's 2.5 count: "2.5 in 18 of 20 (17 in intel-1)".
- **N2.** "Settles earlier than the delay" (A-3 reading) sits uneasily with "EVO at M was not settled at generation 100" two bullets later. Consider "ends earlier than the delay".
- **N3.** In §8, the Scale bullet still lists "one determinism class" and "toxin cost at the bite". The §11 pointer covers this, but "(the addendum, §11, adds both)" would be cleaner.
- **N4.** `msi` in the scorer keys and labels probably reveals the original machine's vendor or name. It's frozen and disclosed in §11 and the prereg README, so it's acceptable. Just make sure the A-label prose never uses it except as a key.

## Answers to questions 1–3

1. **A-5:** No. Nothing in the text implies "no shift". §11.1 says "inside the ±1 band, but its CI excludes 0" and treats it as a difference at generation 100, which is exactly the frozen rule. The heading "The centre shift is under one slot" is accurate. The abstract doesn't mention the +0.66 shift, which is acceptable for a band-hit, though "(+0.66 slot later)" would cost little.
2. **Title:** Literally true, but no longer an honest summary. Under the deferred cost, the population is smaller at both delays (and v1 already had it smaller at S). Use M2's wording or something like it.
3. **§11.2:** Mostly careful. B-2 and B-3 are reported as misses with their CIs, the intel-1 contrast is labelled descriptive, and the w = 2.5 limit is stated. Two phrases overreach: "toward an earlier optimum", which conflates an illness minimum with a fitness optimum, and "not at the minimum", which is too firm given B-3 in the primary class. Fix as in m2.

**Verdict: publish after fixes** (M1, M2, m1–m3; the rest optional).
