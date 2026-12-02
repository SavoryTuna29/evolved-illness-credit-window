# Paper 3 addenda A and B: cost deferred to illness onset, and a fixed-window position sweep (prereg, 12-01)

Status: FROZEN when the sha256 of this file and of `rpa_score.py` is committed in `designs/expRPA_addenda.sha256`,
before any addendum run is queued. Paper 3 = "Evolved illness-credit windows track the toxin delay but settle earlier
than it, ..." (github.com/SavoryTuna29/evolved-illness-credit-window, 99e2bb7). Results will be added to that repo as
an addendum commit.

## 1. Questions (gaps the paper names)
- **A.** Paper 3 §8: "With the cost deferred to illness onset (paper 1's main condition) the results may differ; we did
  not run it." Do the two headline results hold under paper 1's main condition? (1) Evolved windows settle earlier than
  the delay and move with it. (2) The fixed early window (TX) lowers illness relative to the delay-matched window (HAND).
- **B.** Paper 3 §6.3 / §7: the fixed copy of the evolved mean beat the evolving populations, but only one fixed position
  was tested, so we cannot say whether the evolved mean is near the illness-minimising fixed window. Sweep the fixed
  window's centre at M in one-slot steps.

## 2. G25 related-work check (12-01)
Four new alphaXiv queries (2 keyword, 2 embedding, top 8 each; output in `runs/rpa_g25.txt`): cost timing in evolved
taste-aversion credit; window-position sweeps for delayed credit assignment. No hit addresses either question (hits were
LLM credit assignment, eligibility-trace step sizes, unrelated "window" methods). Paper 3's own G25 (7 queries) and its
two pre-registrations (11 queries) stand. Verdict: no prior answer found; the addenda only close gaps in our own paper.

## 3. Design
**Code:** `j2live.py` at e41a1ec adds arms only (no simulator change):
- A: `rp{HAND,EVO,TX}d{S,M}o` = the paper's arms with `st_cost_now` False, paper 1's main condition. Everything else
  identical: delay ranges, windows, founders, K 0, 100 generations. What the flag changes in `sim2.py` (l.1950–1952,
  1978–1985): the bite's energy is credited in full and the toxin debt is removed at onset as min(debt, E); the illness
  signal `illnow` is that removed amount (with cost at the bite it is the full debt); and the onset enters the step's
  reward `rlast`, which the `rw` learner here does not use. The window learner reads only `illnow > 0`, so its input
  changes only when E is 0 at onset (the onset is then neither counted in `ill` nor learned from). A is therefore
  "paper 1's main condition", not a pure cost-timing manipulation, and is described that way.
- B: `rpP{15,25,35,55,65}dM` = `rpTXdM` with the fixed centre moved to 1.5 / 2.5 / 3.5 / 5.5 / 6.5, half-width 2.5
  kept (slots 0..4, 0..5, 1..6, 3..8, 4..9). With TX (c 4.5, slots 2..7) and HAND (slots 5..10 = c 7.5, w 2.5;
  `test_rp.py` test 1) this gives seven positions one slot apart. Cost at the bite, as in the paper. The half-width is
  2.5 as in TX, not the evolved mean half-width at M (2.98).

**Unit tests (`test_rpa.py`, amd-1, e41a1ec; all PASS):** (1) the P arms credit exactly the slots above; (2) each "o" arm
differs from its base arm only in `st_cost_now`, each P arm from `rpTXdM` only in its window founders; (3) rpHANDdS,
rpHANDdM and rpTXdM at e41a1ec are byte-identical to the RP-TX commit c36b92c (400 steps); (4) rpHANDdMo and rpP25dM
diverge from rpHANDdM and rpTXdM by t = 400, and rpP25dM logs wc 2.5 / ww 2.5 with sd 0.

**Pre-freeze smoke (survival and run time only; tags `_rps0` / `_rps1`, 30 generations, never used in the experiment;
nothing else was read; `runs/rpa_smoke_pool.out`):** n_end — EVOdSo 1316, EVOdMo 890 / 875, HANDdSo 1747, HANDdMo 1032,
TXdSo 1849, TXdMo 1042 / 1047 (amd-1 / amd-2); P15 extinct before generation 30, P25 296, P65 360 (one seed each, intel-1).
No cost-at-the-bite arm was smoked alongside, so these numbers do not compare the two cost conditions.

**Blocks, seeds, hosts.** Seed = crc32("j2live|1.4|tag"), the same for every arm of a tag, so all arms of a tag share
world placement and RNG streams.

| Block | Arms | Tags | Hosts | Runs |
|---|---|---|---|---|
| Gate | rpHANDdM_rp2, rpHANDdS_rp2, rpEVOdM_rp2 (amd-1), rpTXdM_rp15 (amd-2), suffix `_rparepro` | 2, 15 | as main block | 4 |
| A | HANDo, EVOo, TXo × S, M | `_rp2`–`_rp21` | tag's main-block host: 2–14 amd-1, 15–21 amd-2 | 120 |
| B-AMD | P15, P25, P35, P55, P65 at M; main-block rpTXdM and rpHANDdM reused | `_rp2`–`_rp21` | as A | 100 |
| B-intel-1 | P15, P25, P35, TX, P55, P65, HAND at M | `_rp22`–`_rp41` (new) | intel-1 only | 140 |

amd-1 and the amd-2 form one determinism class (AMD); intel-1 is another (intel) and its runs are compared only with each
other. cpu3 is not used. All runs `--worlds 1 --gens 100 --steps 40000 --cost-h 1 --diag 1`, within the current caps
(amd-1 6, amd-2 3, intel-1 4). Stage files `runs/stages_rpa_amd.json` (gate, A, B-AMD in that order) and
`runs/stages_rpa_msi.json`.

**Determinism gate (A-G):** the four `_rparepro` runs must be byte-identical (log.csv, diag.csv) to the main block. If it
fails, the contrasts that reuse main-block runs (A-5, HANDo/HAND, all of B-AMD) are not scored; contrasts within new
runs still are, and I come back to the lead.

## 4. Measures (frozen in `rpa_score.py`)
Per-run statistics are Exp RP-TX's, unchanged: last 5 generations (rows whose interval ends inside); `ill` = onset-steps
per agent-step (coincident onsets count once; biases ratios toward 1); `sel` = P(onset | toxic encounter) / P(bite | good
encounter), the exposure-normalised measure; `enc_tox`, `enc_good` = encounters per agent-step; `n` = mean population;
window centre `c_end` = mean logged wc over the last 5 regular rows (rp_score). Added, descriptive for A only:
`tox_bites` = diag's toxic-bite count per agent-step (valid only under deferred cost).
**Survival:** a run survives if it finished with n_end ≥ 50 (A-0, B-0*). A surviving run enters analyses when none of its
statistics is NaN. Pairs are formed per contrast (a tag counts when both runs enter), not one pair set per delay as in
the TX scorer. Ratios: ratio of means over paired tags, 10,000-draw paired bootstrap (seed 0); differences: mean of
paired differences, same bootstrap. Fewer than 15 pairs = unscorable.
**Sweep (B):** positions with ≥ 15 entering runs are scorable; common tags = entering at every scorable position; while
there are fewer than 15, the scorable position with the fewest entering runs is dropped. argmin = the position with the
lowest mean over the common tags, for `ill` (B-1) and for `sel` (B-1s); its bootstrap distribution resamples tags jointly
across positions. **Near** = within one slot of the evolved mean centre at M (Exp RP: 4.65 [4.53, 4.77]): positions 4.5
and 5.5.

## 5. Predictions
Primary: A-1 (addendum A) and B-1 (addendum B). The rest are secondary, uncorrected.

| ID | Prediction | P |
|---|---|---|
| A-G | Gate: all four reruns byte-identical | 0.95 |
| A-0 | ≥ 18/20 survive for each of HANDo, EVOo, TXo at S and M | 0.85 |
| **A-1** | **Illness TXo/HANDo at M: CI upper < 1** | **0.60** |
| A-1x | Exposure unchanged: TXo/HANDo encounter ratios (toxic and good, S and M) all with CI within [0.98, 1.02] | 0.80 |
| A-2 | Illness TXo/HANDo at S: CI upper < 1 | 0.50 |
| A-3 | EVOo window centre at M: CI upper < 7.5 (earlier than the delay midpoint) | 0.75 |
| A-4 | EVOo centre M − S: CI lower > 0 (moves with the delay) | 0.85 |
| A-5 | The condition barely moves the evolved centre at M: paired c_end EVOo − EVO, CI within [−1, 1] | 0.45 |
| A-6 | Population n TXo/HANDo at M: CI lower > 1 (under deferred cost the illness gain becomes a population gain) | 0.20 |
| A-7 | Illness EVOo/HANDo at M: CI upper < 1 | 0.50 |
| B-0 | ≥ 18/20 survive at P35, P55 and P65 (AMD) | 0.70 |
| B-0b | ≥ 18/20 survive at P25 (AMD) | 0.40 |
| B-0c | ≥ 18/20 survive at P15 (AMD) | 0.10 |
| **B-1** | **AMD: `ill` argmin ∈ {4.5, 5.5} and ≥ 80% of bootstrap argmins in that set** | **0.35** |
| B-1s | AMD: B-1's rule on `sel` | 0.30 |
| B-2 | AMD: illness P55/TX, CI lower > 1 (one slot later than TX is worse) | 0.45 |
| B-3 | AMD: illness P35/TX, CI lower > 1 (one slot earlier than TX is worse) | 0.30 |
| B-R1 | intel-1: illness TX/HAND, CI upper < 1 (paper 3's TX-1 in a new class and new seeds) | 0.80 |
| B-R2 | intel-1: B-1's rule | 0.35 |

B-1 / B-1s / B-R2 are unscorable if 4.5 or 5.5 is not a scorable position after the drop rule. **Reasons.** A: the
learner and window are unchanged, and the learner's input changes only at E = 0, so the direction of paper 3's results
should carry over; but deferred cost changes selection (when energy is lost, who dies), hence the moderate
probabilities. A-6 is low because paper 3 found no population gain. B: illness should rise toward HAND on the late side
(TX beat HAND by 17%), while early positions lose causal slots (c 2.5 keeps only slot 5; c 1.5 has none and went extinct
in the smoke), so a minimum around 3.5–4.5 is plausible. That puts substantial weight on 3.5, outside the near set, and
the evolving centre was still falling at generation 100 (−0.31 over the last ~20 generations), hence B-1's 0.35.

## 6. Interpretation rules (fixed now)
- **A-1 / A-2** use paper 3's three-way reading (output as `readings`): CI upper < 1 reduction; CI lower > 1 harmful;
  CI lower > 0.95 (upper ≥ 1) does not reproduce; otherwise inconclusive. If A-1 holds, paper 3's TX result is not
  specific to cost at the bite. The mechanism reading (selectivity vs intake) needs A-1x, as in paper 3; without it the
  mechanism is unresolved.
- **A-3 and A-4 both hold:** "settles earlier than the delay and moves with it" holds under deferred cost. A-5 only says
  whether the condition shifts the evolved centre by more than one slot at generation 100; EVO at M was not settled at
  generation 100, so a shift is read as a difference at generation 100, not between equilibria.
- **A-6 holds:** under deferred cost the transplanted window's illness gain is also a population gain; paper 3's "lower
  illness is not higher fitness" is then specific to cost at the bite.
- **B-1 holds:** the evolved mean centre is within one slot of the best fixed centre (at w 2.5). **Fails with the argmin
  at ≤ 3.5:** the best fixed window sits earlier than the evolved mean. **Fails with the argmin at 6.5 or 7.5:**
  contradicts TX-1 and would need checking. **Fails on the 80% share alone:** the curve is too flat to locate the minimum
  to within the near set.
- **B-1s** is the co-reading for exposure: positions differ in population size and so in encounters per agent. If B-1 and
  B-1s disagree, the `ill` minimum is reported as confounded with intake / density, not as a credit-assignment optimum.
- **Early positions that go extinct** (B-0b, B-0c) are an outcome: those windows are not viable, which the curve reports
  next to the argmin. The argmin is taken over viable positions only, and the result says so.
- The sweep holds w at 2.5 while the evolved mean half-width at M is 2.98; B compares a w-2.5 curve with an evolved mean
  centre and says nothing about width, and nothing about fitness except through survival and the reported `n`.
- **B-R1 / B-R2** replicate within intel-1; they are never pooled with AMD.

## 7. Deviations and stopping
- Crashes are retried from the start on the same host; only clean finishes count; every retry is disclosed.
- Extinction (n_end < 50) is an outcome, not a failure.
- **Stop and come back to the lead if:** A-G fails; any run still crashes after 2 retries; more than 2 runs of one A arm
  go extinct at one delay.
- cpu3 is reserved for another study. If a worker is lost overnight, its tags wait for it (no moving tags across classes).
- Any analysis not listed here is exploratory and labelled so.

## 8. Red-team (pre-freeze, 12-01)
Reviewer: a read-only independent reviewer (a separate Claude agent; review in `expRPA_redteam.md`).
It could not run Python; findings come from reading the code and logs. Result: 4 MAJOR, 6 MINOR, 6 NIT; verdict
"freeze after fixes". Every finding was checked against the code before responding; all accepted.

## 9. Red-team findings and responses
1. **MAJOR, scorer crash** when a sweep block has < 2 scorable positions (e.g. intel-1 not finished): ratios were built after
   an early return. Fixed: ratios first; the scorer was rerun on synthetic inputs with the intel-1 block empty and full.
2. **MAJOR, the near set {3.5, 4.5, 5.5} was not "within one slot" of 4.65** and was widened toward the expected
   outcome. Fixed: near = {4.5, 5.5}; B-1 lowered from 0.55 to 0.35; an argmin at 3.5 now reads "earlier than the
   evolved mean".
3. **MAJOR, `ill` is not exposure-adjusted, and paper 3's exposure check was dropped.** Fixed: encounter statistics
   restored; A-1x (as TX-5) added; B-1s (the same rule on `sel`) added with a disagreement rule (§6).
4. **MAJOR, c 1.5's exclusion and the drop rule could remove the early side.** Fixed: P15 is run (20 AMD + 20 intel-1; it
   costs little if it goes extinct) with its survival registered (B-0c); extinction is reported as an outcome next to
   the argmin (§6). With near = {4.5, 5.5}, failing B-1 "earlier" stays possible even if 1.5 and 2.5 are not viable.
5. **MINOR, EVO path not in the gate.** Fixed: `rpEVOdM_rp2_rparepro` added.
6. **MINOR, three-way reading not in the scorer.** Fixed: `readings` output.
7. **MINOR, "usable" differed from the prereg.** Fixed: survival counts use n_end ≥ 50 only; NaN handling and
   per-contrast pairing stated in §4.
8. **MINOR, deferred cost and `ill`.** Accepted: `illnow` = min(debt, E), so onsets at E = 0 are missed; pending debts of
   dying agents are dropped in both modes. Stated in §3; `tox_bites` added as a descriptive cross-check for A.
9. **MINOR, "about 3× larger populations" compared unlike arms.** Fixed: removed; §3 says the smoke does not compare
   the cost conditions.
10. **MINOR, sweep width 2.5 is not the evolved width 2.98.** Fixed: stated in §3 and §6.
11. **NITs:** NaN in JSON (inherited; kept); missing-file exceptions (kept: a missing file stops scoring loudly); ties go to
    the earliest position (negligible); the survivor helper simplified; the `j2live.py` comment covers c 1.5..6.5 and
    P15 is now run; commit hashes unverifiable in the copy (the freeze commit records them).

**Checks that passed** (reviewer): `stats` / `win_end` faithful to the frozen scorers; bootstrap settings; joint
resampling in the argmin bootstrap; key names; arms differ only as stated; slot mapping; seed pairing and founder RNG;
host pinning; no tag collisions; smoke figures match the logs.
