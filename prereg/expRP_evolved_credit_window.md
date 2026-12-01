# Exp RP: does selection pick and refine a delay-matched credit window from standing variation?

**FROZEN 2026-12-01, before any pilot or main RP run.**
- **Hashes.** This file and `rp_score.py` are hashed in `designs/expRP_evolved_credit_window.sha256` and committed
  before the pilot is queued.
- **Code.** sim2 `rw_win_gene` and the j2live `rp*` arms at commit 7a6ddd2. Unit tests are in `test_rp.py`.
- **History.** The draft is `designs/expRP_evolved_credit_window_DRAFT.md`. The lead set the choices in §8 (11-30,
  around 11 pm and 11:50 pm).

## 1. Question
In paper 1, the illness learner's credit window is set by hand to match the delay: on an illness it blames the bites
made rw_lo..rw_hi steps earlier, where rw_lo..rw_hi is the toxin delay range. A real animal has to evolve that match.

When the window is an evolvable trait and founders carry a range of windows, we ask:
- **Pick.** Does selection pick and refine a delay-matched window? This is the main question.
- **Distance.** How close does it get to the hand-matched window?
- **Performance.** Does avoidance approach the hand-matched learner's?

**What the question is not.** It is not "can evolution move a single wrong window". A design-stage finding (§5) showed
that populations founded with one wrong window die out before selection can act, under cost-at-bite.

**What "replay" means here.** It is an outcome-triggered backward sweep over recent bites, as in reverse replay. It is
not offline or sleep replay.

## 2. G25: closest prior work, and how we differ
- **Queries:** 5 keyword and 3 embedding queries, run 11-30 with an alphaXiv search script. [scheduler / local-file line removed] The top three were read in full on 11-30.
- **Mokashe & Miller 2025, bioRxiv 10.1101/2025.11.08.687292, "Competition between memories for reactivation as a
  mechanism for long-delay credit assignment".**
  - A spiking model of conditioned taste aversion. The intervening-stimulus assembly overshadows the CS more as the
    CS–IS gap grows.
  - Nothing is learned or evolved; the decay profile is set by hand.
  - **Our difference:** whether selection tunes the window.
  - **Shared mechanism:** in our model, a mismatched window blames intervening bites in the same way.
- **Ralambomihanta et al. 2025, arXiv 2506.14598, "Learning From the Past with Cascading Eligibility Traces".**
  - Exponential traces "mix together" events across a delay. A cascade of n states peaks at delay T when
    α = (n − 1)/T.
  - The window is set analytically to the known delay, and weights are trained by gradient descent.
  - Our hand window is the idealised version of their cascade. We ask whether evolution reaches it without being told
    T.
- **Maoutsa 2025, arXiv 2512.09366, "Meta-learning three-factor plasticity rules for structured credit assignment with
  sparse feedback".**
  - Plasticity-rule coefficients are meta-learned by gradient descent.
  - The eligibility time constant is not a meta-parameter. There is no population evolution.
- **Also relevant:**
  - paper 1;
  - temporal value transport (arXiv 1810.06721);
  - emergent replay in RL agents (arXiv 2402.01467);
  - Foster & Wilson 2006 and Ambrose et al. 2016.
- **Verdict.** None tests whether selection in a population tunes the credit window to an ecological delay. The
  search was not exhaustive.

## 3. Model change (commit 7a6ddd2; everything else as in paper 1)
**Base settings (as in paper 1):**
- j2live, `rpe_trace "rw"`, τ 1.4, one world, `--cost-h 1 --diag 1`.
- K = 0, fixed, so the window is the only credit mechanism.
- The toxin cost is paid at the bite (`st_cost_now`, paper 1's C2).
- Delays are S = U[1,3] and M = U[5,10].

**New mode `rw_win_gene`:**
- **The window.** Each agent carries a window centre c = hebb2[1,1,5], clamped to [0, 20], and a half-width
  w = hebb2[1,2,5], clamped to [0, 10].
- **The update.** On an illness onset, the agent blames the bites at buffer indices i with |i − c| ≤ w, using paper
  1's Rescorla–Wagner update averaged over those bites.
- **The buffer.** Index i holds the bite whose onset at delay i would be seen now, so the hand windows are 1..3 (S) and
  5..10 (M). The buffer has 21 slots.
- **Inheritance.** Both loci mutate with sd 0.5 in evolving arms, and are inherited exactly otherwise.
- **Founders.** Each founder draws (c, w) uniformly from its arm's ranges (§4), using its own RNG (seed + 7177), so
  world placement stays paired with HAND.
- **Cost.** The window costs nothing.
- **Logging (RP arms only).**
  - The population mean and sd of c and w (`wc`, `wc_sd`, `ww`, `ww_sd`).
  - `ill`: illness onsets per agent-step over the previous 200 steps.
  - Every toxic bite causes exactly one onset after the delay, so `ill` is the toxic-bite rate.
  - diag.csv's toxic-bite counter is not used: in cost-at-bite mode a toxic bite does not raise in_plant, so it
    under-counts. Paper 1's `cn` runs show about 1,000 counted toxic bites against about 300,000 with the cost
    deferred, at a similar illness rate.

**Unit tests (`test_rp.py`, run on amd-1 at 7a6ddd2, 400 steps; all PASS):**
1. **Identity.** A gene window pinned at the hand window (`rpFIX`) gives diag.csv and log.csv identical to `rpHAND` at
   S and M. This needed the window sums to run over the smallest covering slice; a full-buffer sum differed by about
   1e-8.
2. **Flag off.** g0dMcn and g4dSckn are byte-identical to the pre-RP commit adca394.
3. **Inheritance.** WIDE's loci stay exactly at 10/10 with sd 0. EVO's loci vary, and all values are inside the clamps.
4. **Logging.** RP arms log `wc`, `wc_sd`, `ww`, `ww_sd` and `ill`; other arms keep their old header.

## 4. Arms (toxin cost at the bite in all; K = 0)
| Arm | Window | Founders: c, w | Role |
|---|---|---|---|
| HAND | rw_lo..rw_hi = the delay range | n/a | upper reference |
| WIDE | gene window, not mutating | c = 10, w = 10 (all 21 slots) | survival reference only |
| EVO | evolvable | c ~ U[0,20], w ~ U[0,5] | main arm |
| EVOfar | evolvable | c ~ U[12,20], w ~ U[0,2] (excludes the M delay range) | variation without the answer |
| EVOshuf | evolvable, illness signal permuted across agents | as EVO | drift null |

**Runs:**
- Delays S and M; `--gens 100 --steps 40000`.
- Tags `_rp2`–`_rp21` (seed = crc32 of "j2live|1.4|tag"). All ten runs of a tag go on one host: tags 2–14 on amd-1,
  15–21 on amd-2. `_rp0` and `_rp1` are not used (see §5).
- 200 runs in total, about 40 CPU-hours.

**Hardware:** amd-1 and amd-2 only. They form one determinism class (AMD; CPU runs row-identical, NOTEBOOK
11-28). intel-1 and cpu3 are not used. `rpFIX` is a unit-test arm and is not run.

## 5. Design-stage findings (before freeze; disclosed)
**First design: one window for all founders.**
- EVO (10, 10), EVOfar (16, 2) and the WIDE (10, 10) reference all collapsed within about 5–10 generations under
  cost-at-bite. This came from a 1,200-step scorer smoke on amd-1, tags _rp0/_rp1. Those were planned main tags, so the main
  block was moved to `_rp2`–`_rp21`, and no seed seen in any smoke enters the experiment.
- The illness rate was about 0.23 against about 0.14 for HAND, at delay M.
- Example (M, tag _rp0):

  | Arm | n at t = 200 / 600 / 1,200 |
  |---|---|
  | HAND | 357 / 419 / 490 |
  | WIDE | 118 / 27 / extinct at t = 1,000 |
  | EVO | 130 / 39 / 5 |
  | EVOshuf | extinct at t = 800 |

- Delay S was the same (HAND grew to about 1,500; WIDE fell to 14).
- **This is a result in itself:** under cost-at-bite in this world, credit precision decides population survival.
- **It is also why the founders now carry standing variation** (lead, 11-30).
- The smoke's other outputs, illness rates and window means, were printed by the scorer smoke and seen. They are not
  used.

**Survival smoke with the new founders (lead's condition; disclosed).**
- `rp_smoke_survival.py`: EVO at S and M, tags _rps0/_rps1, to generation 30. Only n_end was read.
- Results: n_end 1,527 and 1,497 at S; 346 and 426 at M. All survived, so it PASSED.
- Neither smoke's tags are used again.

## 6. Pilot: build and premise check (lead, 11-30; disclosed)
- **Runs:** tags `_rpp0` and `_rpp1` × HAND and WIDE × delay M, 100 generations.
- **Readout:** only the toxic-bite (illness-onset) rate over the last 5 generations each run reached
  (`python rp_score.py --pilot`). WIDE is expected to go extinct early; its rate is then read over its last 5
  generations before extinction.
- **Rule:** the premise passes if HAND/WIDE ≤ 0.9 in both seeds. If it fails, stop and go back to the lead. If it
  passes, the main 200 are queued unchanged.
- **Pooling:** pilot seeds are never pooled with the main seeds.

## 7. Readouts and predictions (final)
**Readouts (`rp_score.py`):**
- **Window.** c_end and w_end are the mean of the logged population means over the last 5 regular log rows
  (t % 200 = 0). The extra row written when a run stops is excluded.
- **Performance.** tox is the mean `ill` over regular log rows whose 200-step window lies within the last 5
  generations reached.
- **Survival.** A run survives if it finished with n ≥ 50.
  - Survivor counts per arm and delay are pre-registered readouts.
  - A tag enters a contrast only if every run in that contrast survives; n is stated with each contrast.
- **Statistics.** Per-tag values, given as means with a 95% percentile bootstrap over tags (10,000 resamples, seed 0).
  Comparisons are paired by tag.

| ID | Prediction | P |
|---|---|---|
| RP-0 (viability gate) | HAND survives in ≥ 18/20 seeds at both S and M | 0.85 |
| RP-W (design-stage finding, confirmed at scale) | WIDE survives in ≤ 2/20 at both S and M | 0.85 |
| RP-1 (primary) | EVO: c_end(M) − c_end(S) > 0, CI excludes 0 (tags surviving at both delays) | 0.70 |
| RP-2 | EVO at M: the c_end CI includes 7.5 (the hand window's centre) | 0.40 |
| RP-3 | EVOshuf: c_end(M) − c_end(S) CI includes 0 and \|mean\| is smaller than EVO's. Scored over tags surviving at both delays; **unscorable if fewer than 10** | 0.55 |
| RP-4 | At M: EVO/HAND tox (ratio of means) ≤ 1.2, with bootstrap CI upper bound < 1.5 | 0.45 |
| RP-5 | EVO: w_end(M) − w_end(S) > 0, CI excludes 0 (the M delay range is wider: hand half-widths 2.5 vs 1) | 0.45 |
| RP-6a | EVOfar at M survives in fewer seeds than EVO at M. Extinction is an allowed outcome; survival is the readout | 0.70 |
| RP-6b | EVOfar at M: c_end < 12 (CI upper bound < 12), over survivors; **unscorable if fewer than 10 survive** | 0.30 |

- **If RP-0 fails,** the window predictions are reported but called uninformative.
- **If RP-1 misses with RP-0 holding,** we report that selection did not pick a delay-matched window in 100
  generations.
- **G24 note.** Our paper-1 misses ran toward over-predicting evolutionary convergence (LR-2). The movement
  predictions are set with that in mind.
- **Founder means.** Founders' mean c is 10 at both delays, so RP-1 measures divergence driven by selection. The
  founders' mean w is 2.5, which lies between the hand values for S and M.

## 8. Choices set by the lead (11-30)
1. **Generations:** fixed at 100. The pilot that would have decided the generation count was dropped.
2. **Window cost:** none in the main arms. The pilot is a premise check (§6).
3. **Delay X:** not run.
4. **Hardware:** amd-1 and amd-2, with all of a tag's arms on one host.
5. **After the first-design extinction (§5):**
   - Founders carry standing variation, not the deferred cost, which would bring back paper 1's cost-escape confound.
   - WIDE is a survival reference only. RP-0 and RP-4 are anchored on HAND.
   - EVOfar draws c ~ U[12,20], w ~ U[0,2].
   - EVOshuf's survival is a readout, and its RP-3 threshold is 10.
   - A survival smoke runs before freeze (§5).

## 9. Reporting
- All predictions are reported whatever they show.
- Anything not in §7 is labelled post hoc.
- After the pilot passes, the main block is queued without a further check-in unless something deviates. Any
  deviation is recorded here, dated, before scoring.
