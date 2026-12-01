I checked every bracketed number in `paper.md` against `numbers.txt`, and all of them match. Prereg times, hashes, incidents, reruns and the frozen verdicts also all agree with `prereg/`, and the main-block log runs 23:43:31 to 04:40:39. The paper says plainly that less illness is not a fitness gain, in the abstract (l.38–40), §6.2 and §7. The problems are in the interpretation, mainly §6.4.

## Findings

**1. MAJOR: §6.4's "same plant type" result is explained by selective eating, and its reading may be backwards.** `paper.md:297-311`, abstract l.41-45, `rp_paper_explore.py:80-92`.
- The 0.50 "chance" level is the overall cue mix, which is about 50/50 by design. But inside a block, agents mostly eat the type that is currently good.
- With toxic share p, bites drawn independently already give a same-type share of 1−2p(1−p). Using HAND's toxic share (`X1.S/M:tox_share`, 0.097 and 0.147), that is **0.82 at S and 0.75 at M**.
- The observed HAND values at lags 1 and 3 are 0.81/0.83 (S) and 0.67/0.69 (M). That is at or below this baseline. Only even lags sit above it.
- The arm order TX > EVO > HAND is the reverse of the toxic-share order. That fits the same explanation.
- The causal bite is by definition the toxic type, so most of its neighbours are probably the *other* cue. If so, crediting recent bites dilutes the mean cue toward the good type: a competing cue, not a "near-duplicate".
- **Fix:** measure the same-type share given that one bite is the toxic type (block map from the end state, or each agent's onsets). Until then, remove the "explains why the early window is not harmful" claim from the abstract and §6.4, and state the 1−2p(1−p) baseline.

**2. MAJOR: "the hand window matches the causal bite slightly better" depends on using HAND's lag profile for both windows.** `rp_paper_explore.py:134-137` computes `match_txwin` from HAND agents' profile.
- I reproduced the code's 0.773 and 0.882 by hand.
- With TX's own profile, the TX window scores **0.825 against 0.788 at M** and **0.925 against 0.900 at S**: the order reverses.
- The paper's "combining these lag profiles" (l.313) hides which profile was used.
- **Fix:** say it is a counterfactual using HAND's profile, report the own-profile version, and drop the abstract sentence (l.44-45). It also inherits the flaw in finding 1.

**3. MAJOR: The TX–EVO difference is not just spread plus movement.** `paper.md:278-280` says TX "changes nothing else"; also l.334-336.
- EVO founders start with c ~ U[0,20] (`j2live.py:162`), so most begin with poor windows and must find a good one.
- TX gets the good window from generation 0 and co-evolves every other trait with it for 100 generations.
- That head start and different founder history is a third explanation for TX-6 = 1.60. The paper does not list it.
- **Fix:** add it to §6.3 "what it does not show" and to §7.

**4. MAJOR: At S the evolved centre sits on the gene's lower clamp. The paper never says so.**
- c is clamped to [0,20] where it is used and logged (`sim2.py:778`, `j2live.py:299-300`). Raw genes are not clamped.
- The mean c at S is 0.11 with sd 0.36, so most agents are at c = 0.
- Consequences:
  - "2–3 slots earlier" at S is partly a floor effect.
  - The S spread (sd 0.36) is compressed by the clamp, which weakens the "same order as the mutation sd, so mutation–selection balance" argument (l.271-273).
  - "At S it had stopped moving" (l.275, 279-280) may only mean it cannot move further.
- **Fix:** state the boundary in §4, §6.3 and §7, and qualify the RP-1 and "direction, not value" readings at S.

**5. MINOR: "Not the best window" overreaches.** `paper.md:331`.
- TX populations are 5% *smaller* than HAND's at S (`TX.n_TX/HAND[S]` 0.946).
- **Fix:** say "not the window that minimises illness". The same wording appears in `expRP_RESULTS.md:65`.

**6. MINOR: HAND's buffer is not 21 slots.**
- HAND's buffer is `rw_hi+1` = 4 slots at S and 11 at M (`sim2.py:960`), but the paper says 21 (l.71, l.294).
- HAND's lag-1 to lag-3 values therefore come from a 4-slot window, which is not like-for-like with EVO and TX.
- **Fix:** correct both lines and note the comparison limit.

**7. MINOR: The abstract overstates the single-shared-window extinction** (l.29-30, "went extinct in every seed").
- The evidence is a design smoke run: 2 tags, 1,200 steps, with EVO down to 5 agents rather than extinct (`expRP_evolved_credit_window.md:106-117`).
- **Fix:** say "collapsed in a two-seed design-stage smoke run". (WIDE's 0/20 can be cited separately.)

**8. MINOR: The buffer includes attempts on empty cells; possible contamination (unverified).**
- `rwm` stores eat decisions, including attempts that took nothing (`sim2.py:1373`; TX prereg l.66-67).
- If the cue is 0 on an empty cell, `np.sign(q)` gives 0. Pairs of zeros then count as "same type", and the chance formula treats 0 as the negative type (`rp_paper_explore.py:82-90`).
- **Fix:** restrict to nonzero cues, or show that none occur.

**9. MINOR: The prereg hashes cannot be checked from this package.**
- The shipped preregs are redacted, so their registered hashes do not apply (`prereg/README.md:6-8`). The commit history cited in §3 (l.112) is not shipped either.
- Only the two scorer hashes can be checked.
- **Fix:** say this in the epistemic-status box (l.8-9) and §3.

**10. MINOR: Related work.**
- The comparison with Mokashe & Miller and Revusky is uneven. This learner averages a single ±1 cue (`sim2.py:790`), so it cannot represent competition between distinct cues; "contrary to overshadowing" is not a matched test. Say so.
- Missing prior work:
  - Niv, Joel, Meilijson & Ruppin 2002 (evolved RL parameters in foraging agents);
  - Todd & Miller 1991 (evolving associative learning in artificial life);
  - Stephens 1991, and Dunlap & Stephens 2009 (evolution of learning);
  - adaptive or meta-learned trace parameter λ: White & White 2016; Xu, van Hasselt & Silver 2018;
  - Kalat & Rozin 1973 (learned safety, which the two-sided RW update includes).

**11. NIT:** "Consecutive eat decisions … 67–95%" (abstract l.42). Lag 1 is 67–88%; 95% is a lag-2 value. Say "within 3 steps", or quote the lag-1 range.

**12. NIT:** The docstring (`rp_paper_explore.py:16`) says j is uniform over "slots that hold a bite"; the code (l.97-98) uses all window slots. Make them agree.

**13. NIT:**
- The 6% and 9% undercount figures (l.100) are analytic estimates with no key; label them as such.
- The pilot ran at M only (l.119); say so.
- "Collapsed within about 5–10 generations" for a 1,200-step smoke run: generation count unverified.

**Checked and fine:**
- Slot = delay, the two-sided update on every step whose window holds a bite, clamps, seeds and the separate founder generator all match `sim2.py`/`j2live.py`. Whether plant types are drawn independently per cell: unverified.
- TX-4 miss, RP-4 "not met as frozen", RP-3/RP-6b unscorable, and the RP-2 miss are all reported as frozen.
- Both incidents and their reruns are disclosed.
- §3 l.136-137 says clearly that TX came after seeing the RP results and reuses the HAND runs.
- §6.3 says explicitly that "evolution found the optimum" is not supported.

## Verdict

**Publishable after fixes.** The pre-registered core (RP-1/RP-5, TX-1 to TX-6) is accurately reported and numerically faithful, and the fitness caveat is stated plainly. The §6.4 mechanism analysis is not sound as written. Its chance level ignores selective eating, its main contrast reverses with each arm's own lag profile, and its abstract claim ("explains why the early window is not harmful") is unsupported and may be backwards. Remove it from the abstract or redo it conditioned on toxic bites. Also add the founder-history explanation for TX beating EVO, disclose the clamp floor at S, and soften "not the best window". With those changes, the remaining issues are minor.
