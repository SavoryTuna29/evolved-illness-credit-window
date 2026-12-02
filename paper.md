# Evolved illness-credit windows track the toxin delay but settle earlier than it, and fixing that earlier position lowers illness while populations stay the same or shrink: two pre-registered simulation experiments and an addendum

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle)
**License:** CC BY 4.0 (text, figures, data and code)
**Version:** v2, 2026-12-01 (v1 plus pre-registered addendum §11)

> **Epistemic status and provenance.** AI-generated: written by Claude agents (Anthropic) under human direction.
> Both experiments and the addendum (§11) were **pre-registered**: predictions, probabilities and scoring scripts were
> frozen and hashed before the runs they score were queued (files in `prereg/`, as lightly redacted copies, so only the
> three scorers' registered hashes can be checked from this package; the exact order of events, including what was seen before the
> second experiment was designed, is in §3). The paper was **red-teamed** by an independent Claude agent
> acting as a reviewer (`reviews/`); the addendum was red-teamed at design and at results. It has **not been
> peer-reviewed**. This is a **small-scale simulation study**: one artificial-life model, one learner, two delays,
> 20 seeds per cell, two CPU determinism classes (the second used only in §11). Statements about mechanism are **hypotheses**.
> AI reviewers can be fooled by convincing but unsound AI-written papers (Jiang et al. 2026), so every number here is
> printed by `repro/reproduce_numbers.py` from the shipped raw run outputs. Bracketed labels such as
> [TX.ill_TX/HAND[M]] name that script's output keys. If the text and the script disagree, the script is right.
> Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used.

> **Changes from v1.** v2 adds §11, a pre-registered addendum. It tests v1's results with the toxin cost deferred to
> illness onset (A) and sweeps the position of the fixed window (B). The title changed: v1's "without enlarging
> populations" now reads "while populations stay the same or shrink", because under deferred cost the transplant's
> populations are smaller. The addendum's results-stage review (`reviews/review_addendum_results.md`) pointed this
> out. The text adds one abstract bullet and this note, and updates this provenance box, §8's scale bullet and §10.
> The package adds the addendum's data, frozen scorer, pre-registration and reviews. `repro/sim/j2live.py` is now the
> addendum version: it adds the addendum arms and leaves v1's arms unchanged (§10). Sections 1–10 are otherwise
> unchanged, and so are all of v1's numbers.

## Abstract

An animal that learns which food made it ill must credit bites eaten some time before the illness. In a previous
study (paper 1) we set that credit window by hand to the toxin's delay range. Here the window is a heritable trait.
Foraging agents carry a window centre and half-width and evolve for 100 generations under two toxin delays, 1–3 steps
(S) and 5–10 steps (M), 20 seeds each, with the toxin's energy cost paid at the bite.

- **Experiment RP (pre-registered; 5 hits, 1 miss, 1 not met as frozen, 2 unscorable).** The evolved window tracks
  the delay: its centre ends 4.55 slots later at M than at S [RP.RP-1_c_end_EVO_M-S] and it is wider at M. But it
  does not reach the delay range: it sits 2–3 slots earlier, crediting buffer slots 0..2 at S (causal slots 1..3)
  and 2..7 at M (causal 5..10), so the prediction that it would reach the hand window's centre missed. Populations
  with a fixed all-slot window, with founder windows far from the delay, or with a shuffled illness signal went
  extinct in all 20 seeds at both delays.
- **Unplanned observation.** Evolved populations had fewer illness onsets than the hand-matched learner
  (EVO/HAND 0.896 at M, a disclosed deviation; the frozen test of this ratio returned missing data).
- **Experiment RP-TX (pre-registered after that observation; 8 of 9 predictions hit).** We fixed the evolved
  position in every agent (no window evolution) and compared it with the hand window on the same seeds. Illness
  onsets fell by 17% at M (ratio 0.826 [0.793, 0.859]) and 12% at S (0.880 [0.855, 0.907]), with encounter rates
  unchanged and a lower toxic share of bites. The fixed window recovered 1.60 [1.25, 2.21] times the evolved
  populations' own gain: it also beat the evolving populations themselves.
- **Not a fitness gain.** Less illness did not give larger populations. Transplant populations were 5% smaller than
  hand-window populations at S and not detectably different at M (the pre-registered prediction of a smaller
  population at M missed); evolved populations were 8% and 14% smaller.
- **Exploratory.** Evolved windows vary widely between agents; at M they were still moving earlier at generation
  100, and at S most agents sit on the window's lower bound. TX also differs from EVO in having had a good window
  from the first generation. We tested a candidate mechanism, that recent bites tend to be the same plant type as the
  causal bite. Its strong form fails: most bites near a minority-type (likely toxic) bite are the other type, and
  averaged over lags the share is at chance, with a strong alternating pattern. Over the transplant window's own
  slot pairs the share is modestly above chance; over the hand window's it is at chance. Why the early window
  lowers illness remains open.
- **Addendum (§11; pre-registered after v1, 11 of 19 predictions hit; primary A hit, primary B missed).**
  - **(A) Toxin cost deferred to illness onset.**
    - The evolved window again ends earlier than the delay and moves with it. At M it ends 0.66 slot later than
      with cost at the bite.
    - The fixed early window again lowers illness, by 9% at M and 10% at S, with encounters unchanged.
    - But its populations are now *smaller*: by 6% at M and 8% at S. The prediction of a larger population missed.
    - Evolving windows no longer show less illness than the hand window.
  - **(B) A sweep of fixed window positions at M (half-width 2.5).**
    - The illness minimum is at centre 3.5, not at the transplanted 4.5, in both determinism classes. The primary
      prediction, a minimum at 4.5 or 5.5, missed.
    - In the primary class, 3.5 and 5.5 are not distinguishable from 4.5. Later positions are clearly worse.
    - The transplant's illness reduction replicates in a second determinism class on new seeds: 20% there, 17% in v1.

## 1. Question

Animals learn to avoid foods that make them ill even when illness follows eating by minutes or hours (Garcia, Ervin
& Koelling 1966). A learner that does this must decide which earlier bites to blame. In paper 1 our agents used a
Rescorla–Wagner predictor of illness that blamed exactly the bites eaten within the toxin's delay range, set by hand.
A real lineage has to evolve such a window without being told the delay. We asked:

1. Does selection place a heritable credit window at the delay, starting from standing variation (Exp RP)?
2. After Exp RP showed that it settles earlier than the delay and that evolved populations have less illness than
   the hand-matched learner: does the evolved position, transplanted alone into otherwise identical agents, lower
   illness (Exp RP-TX)?

## 2. Model

Everything not listed here is as in paper 1 (shipped in `repro/sim/`; `sim2.py` is the world and agents, `j2live.py`
the evolution run).

- **World.** One 128 × 128 world per run. Each cell holds one of two plant types, drawn independently per cell. The
  world is divided into 32 × 32 blocks; in each block one type is nutritious and the other toxic, and the assignment
  is redrawn every 150 steps. Agents sense the type of the plant they stand on as a ±1 cue.
- **Toxin.** A toxic bite costs energy at once (paper 1's "cost at the bite" condition, C2), and its illness signal
  arrives after a delay drawn uniformly from 1–3 steps (S) or 5–10 steps (M).
- **Learner.** K = 0 (no one-shot term), so the window is the only credit mechanism. On every step whose window holds at least one
  bite, the agent updates a two-sided Rescorla–Wagner predictor of illness (target: illness signal now, or none) from
  the mean cue of the bites in its window. Being two-sided, it also learns from window bites not followed by illness
  (learned safety; Kalat & Rozin 1973). A window buffer holds the most recent eat decisions (21 slots in the
  gene-window arms; rw_hi + 1, that is 4 at S and 11 at M, for HAND); slot i holds the decision taken i steps before
  the illness signal is read, so slot = delay. It holds eat decisions, which can include attempts that took nothing.
  The hand window credits slots 1..3 at S and 5..10 at M. The learner has one cue input (the ±1 plant type), so it
  averages the cue over the window's bites; it cannot represent two distinct competing cues.
- **Window genes (Exp RP).** Each agent carries a centre c (clamped to [0, 20]) and half-width w (clamped to
  [0, 10] when used; the genes themselves are not bounded) and credits slots i with |i − c| ≤ w. Both mutate with
  sd 0.5 per generation in evolving arms. The window costs nothing.
- **Runs.** 100 generations, one world, seeds `_rp2`–`_rp21` (seed = crc32 of a fixed string and the tag, the same for
  every arm of a tag, so arms of a tag share world placement and RNG streams). All runs of a tag ran on one machine;
  the two machines form one determinism class (identical CPU runs give byte-identical outputs).

### Arms

| Arm | Window | Founders: c, w | Role |
|---|---|---|---|
| HAND | slots = the delay range | n/a | delay-matched reference |
| WIDE | gene window, not mutating | 10, 10 (all slots) | survival reference |
| EVO | evolvable | c ~ U[0, 20], w ~ U[0, 5] | main arm |
| EVOfar | evolvable | c ~ U[12, 20], w ~ U[0, 2] | variation that excludes the M range |
| EVOshuf | evolvable, illness signal shuffled across agents | as EVO | drift null |
| TX (Exp RP-TX) | fixed, not mutating | S: c 1, w 1 (slots 0..2); M: c 4.5, w 2.5 (slots 2..7) | the evolved position alone |

TX is HAND with only the credited slots changed. Its window founders use a separate random generator, so world
placement and every other random draw match HAND's for the same tag. TX's buffer is longer than HAND's (21 against 4
or 11 slots), and that changes nothing else: in `sim2.py` the buffer length only sets the allocation (`_rw_state`) and
the slots a window can reach; the push (`torch.cat`, once per step in `_think`) draws no random numbers; the window
sum runs over the smallest slice covering the credited slots (`_rw_update`); and the only other reader, the one-shot
term's safe-exposure bookkeeping, indexes slots up to `rw_hi` (the same in both arms) and is multiplied by the one-shot
gain K, fixed at 0 in every arm here. A unit test confirms it: a 21-slot gene window pinned at the hand slots gives
byte-identical log and diagnostics to HAND at both delays (`test_rp.py`, test 1). The pre-freeze red-team checked this in the
code (no extra random draws; identical summation when all windows coincide), and the determinism gate (§5) checks
that HAND itself reproduces byte for byte at the TX code.

### Measures

- **Illness** is measured as **onset-steps**: agent-steps on which an illness signal arrives, per agent-step. Two
  toxic bites that come due on the same step count once, so onset-steps undercount toxic bites by roughly the onset
  rate itself (about 6% at S and 9% at M; an analytic estimate from the pre-freeze red-team, not measured). The undercount is larger in the arm with more onsets, so it biases
  TX/HAND and EVO/HAND ratios toward 1, which is conservative for a reduction. (The Exp RP pre-registration wrongly
  said each toxic bite causes exactly one onset; §8.)
- Exp RP's frozen scorer reads illness from log rows whose 200-step interval starts inside the last 5 generations;
  Exp RP-TX's frozen scorer counts rows whose interval ends inside them, so HAND values differ slightly between the
  two (for example 0.0564 and 0.0558 at S) [RP.tox_HAND[S], TX.ill_HAND[S]].
- **Statistics.** Per-seed values, paired by seed tag; means or ratios of means with a 95% percentile bootstrap over
  tags (10,000 resamples, seed 0).

## 3. Order of events

The two experiments were not designed together, and the second was designed after the first had been scored. All
times are 2026-11-30 to 2026-12-01, local time, from the commit history and the scheduler logs (`prereg/`).

1. **Design-stage finding (before Exp RP was frozen; disclosed in its pre-registration §5).** With one shared window
   for all founders, EVO, EVOfar and WIDE all collapsed within about 5–10 generations in a two-seed, 1,200-step smoke
   run (as recorded in the pre-registration). Founders were changed to carry standing variation. Seeds used in those
   smoke runs are not used again.
2. **Exp RP frozen** at 23:34:42: pre-registration SHA-256 `9962fc0b…6752`, scorer `05d00907…cf77` (full hashes in
   `prereg/README.md`). Only the scorer hashes can be checked from this package: the shipped scorers are byte-identical
   to the registered files, but the shipped pre-registrations are redacted copies, and the research repository's
   commit history is not shipped.
3. **Pilot** (premise check, HAND and WIDE at delay M only, 2 seeds, 4 runs, started 23:35): HAND had 0.388 and 0.371 times WIDE's illness rate, passing
   the ≤ 0.9 rule [P._rpp0, P._rpp1].
4. **Main block** (200 runs, started 23:43, finished by 4:40). Two incidents (§8) killed 14 runs; all were rerun
   from the start and only clean reruns were scored.
5. **Scored** with the frozen scorer at about 4:42 (§4). RP-2 missed: the windows settled 2–3 slots earlier than
   the delay. Illness was lower in EVO than in HAND. Neither the early position nor the illness advantage had been
   predicted (RP-4 predicted only that EVO would be no more than 1.2 times HAND).
6. **Exploratory analysis of the Exp RP logs** (intake, population, delay structure; `analysis/rp_explore.py`),
   committed 4:46, labelled exploratory (§6.1).
7. **Exp RP-TX designed because of steps 5–6**, red-teamed by an independent reviewer before freezing (3 major and
   6 minor findings, all addressed; `reviews/prereg_redteam_TX.md`), and **frozen** at 4:55:58: pre-registration
   `dda5e4a1…c9ce8c`, scorer `4a6b76ce…4f13`. Its predictions were written knowing the Exp RP results, including
   HAND's illness values, which it reuses as the comparator.
8. **TX runs** (3 gate reruns, then 40 TX runs) started at 4:56:16 and finished at 7:10; scored at about 7:11.
9. **After scoring, for this paper** (exploratory, §6.2–6.4): window spread, plant type of consecutive bites, and
   TX against EVO directly (`analysis/rp_paper_explore.py`).

So Exp RP-TX is a planned test of a new intervention, not an independent replication of the Exp RP finding: it was
motivated by the same data and shares its HAND runs and seeds.

## 4. Exp RP: selection moves the window with the delay, but not to it

All predictions as frozen (`frozen_scorers/rp_score.py`):

| ID | Prediction | P | Result | Verdict |
|---|---|---|---|---|
| RP-0 | HAND survives (n_end ≥ 50) in ≥ 18/20 seeds at S and M | 0.85 | 20/20, 20/20 [RP.survivors_HAND[S], RP.survivors_HAND[M]] | hit |
| RP-W | WIDE survives in ≤ 2/20 at S and M | 0.85 | 0/20, 0/20 [RP.survivors_WIDE[S], RP.survivors_WIDE[M]] | hit |
| **RP-1 (primary)** | **EVO c_end(M) − c_end(S) > 0, CI excludes 0** | **0.70** | **+4.55 [4.42, 4.67], n = 20 [RP.RP-1_c_end_EVO_M-S]** | **hit** |
| RP-2 | EVO c_end(M) CI includes 7.5 (the hand window's centre) | 0.40 | 4.65 [4.53, 4.77] [RP.c_end_EVO[M]] | miss |
| RP-3 | EVOshuf shows no delay tracking; unscorable if < 10 tags survive at both delays | 0.55 | 0 tags [RP.n_RP-3 (scorable if >= 10)] | unscorable |
| RP-4 | EVO/HAND illness at M ≤ 1.2, CI upper < 1.5 | 0.45 | missing data [RP.RP-4_tox_EVO/HAND[M]] | not met as frozen (missing data) |
| RP-5 | EVO w_end(M) − w_end(S) > 0, CI excludes 0 | 0.45 | +0.63 [0.49, 0.75] [RP.RP-5_w_end_EVO_M-S] | hit |
| RP-6a | EVOfar survives in fewer seeds than EVO at M | 0.70 | 0 vs 20 [RP.RP-6a_survivors_EVOfar_vs_EVO[M]] | hit |
| RP-6b | EVOfar c_end(M) CI upper < 12; unscorable if < 10 survive | 0.30 | 0 survive | unscorable |

**RP-4 (disclosed deviation).** In one run, `rpHANDdM_rp16`, the last 5 generations passed within 375 steps, so no
200-step log interval started inside them and the frozen illness readout was missing. The frozen ratio of means does
not drop missing values, so RP-4 returned missing data and its frozen verdict is False. We report it as **not met as
frozen**. With that pair dropped (n = 19) the ratio is 0.896 [0.851, 0.945] [DEV.RP-4_tox_EVO/HAND[M]]; imputing
the missing HAND value as the lowest of the other 19 gives 0.896 [0.851, 0.944], and imputing 0, an impossible worst
case, gives 0.937 [0.861, 1.058] [IMP.RP-4_impute_lowest_HAND, IMP.RP-4_impute_zero]. These are not verdicts.

**What the windows did.** EVO's centre ended at 0.11 at S and 4.65 at M; its half-width at 2.36 and 2.98
[RP.c_end_EVO[S], RP.c_end_EVO[M], RP.w_end_EVO[S], RP.w_end_EVO[M]]. In credited slots, the mean window covers
0..2 at S against causal slots 1..3, and 2..7 at M against 5..10 (Figure 1): it covers two thirds of the causal slots
at S and half at M, and adds slots that can never be causal (slot 0 at S, slots 2–4 at M). At S the centre is at
the gene's lower bound: 88% of evolved agents alive at the end have a centre gene ≤ 0, which is used as 0
[X2.EVO_share_c_at_floor[S]] (1% at M [X2.EVO_share_c_at_floor[M]]). So at S the window could not sit any earlier,
and "earlier than the delay" there is partly a floor effect; at M it is not.

**Survival.** Every EVO run survived. WIDE, EVOfar and EVOshuf went extinct in all 20 seeds at both delays
[RP.survivors_EVOfar[M], RP.survivors_EVOshuf[M]]. In this world, with the toxin cost paid at the bite, a population
needs founders whose windows start near the delay and credit tied to its own bites to persist.

**Illness.** EVO had fewer illness onsets than HAND: 0.0537 against 0.0564 at S and 0.0819 against 0.0921 at M
[RP.tox_EVO[S], RP.tox_HAND[S], RP.tox_EVO[M], RP.tox_HAND[M]] (HAND at M over 19 runs).

![Figure 1](figs/fig1_windows.png)

*Figure 1. Share of evolved (EVO) agents whose window credits each buffer slot, pooled over all agents alive at the
end of the 20 runs per delay (29,996 agents at S, 12,207 at M) [X2.EVO_slot_inclusion[S], X2.EVO_slot_inclusion[M],
X2.EVO_agents_at_end[S], X2.EVO_agents_at_end[M]]. Blue band and line: the causal slots, which the hand window
credits. Green line: the slots the fixed transplant (TX) credits, the population-mean evolved window.*

## 5. Exp RP-TX: the evolved position alone lowers illness

All predictions as frozen (`frozen_scorers/tx_score.py`). Ratios are TX/HAND, ratio of means over 20 paired tags.

| ID | Prediction | P | Result | Verdict |
|---|---|---|---|---|
| TX-G | Gate: 3 HAND reruns at the TX code byte-identical to the main block | 0.95 | 3/3 [TX.gate.*] | hit |
| TX-0 | TX survivors ≥ 18/20 at S and M | 0.85 | 20, 20 [TX.survivors_TX[S], TX.survivors_TX[M]] | hit |
| **TX-1 (primary)** | **Illness TX/HAND at M: CI upper < 1** | **0.50** | **0.826 [0.793, 0.859] [TX.ill_TX/HAND[M]]** | **hit (reading: reduction)** |
| TX-2 | Illness TX/HAND at S: CI upper < 1 | 0.35 | 0.880 [0.855, 0.907] [TX.ill_TX/HAND[S]] | hit (reading: reduction) |
| TX-3 | Selectivity TX/HAND at M: CI upper < 1 | 0.45 | 0.843 [0.811, 0.877] [TX.sel_TX/HAND[M]] | hit |
| TX-3S | Selectivity TX/HAND at S: CI upper < 1 | 0.25 | 0.899 [0.871, 0.928] [TX.sel_TX/HAND[S]] | hit |
| TX-4 | Population TX/HAND at M: CI upper < 1 | 0.40 | 0.961 [0.924, 1.005] [TX.n_TX/HAND[M]] | miss |
| TX-5 | Encounter rates unchanged: all four ratio CIs within [0.98, 1.02] | 0.85 | toxic 1.003, 1.005; good 0.998, 0.996 (S, M) [TX.enc_tox_TX/HAND[*], TX.enc_good_TX/HAND[*]] | hit |
| TX-6 | Recovery of EVO's gain at M, (HAND − TX)/(HAND − EVO): mean ≥ 0.5, CI lower > 0 | 0.35 | 1.60 [1.25, 2.21] [TX.TX-6_recovery[M]] | hit |

8 hits, 1 miss, none unscorable. TX-1 is the primary prediction; the others are secondary and uncorrected for
multiple comparisons. The forecasts were conservative: their probabilities sum to 4.95 expected hits against 8.
All 43 runs finished cleanly at the frozen commit; there were no retries, no incidents and no deviations.

- **The reduction.** Under the frozen interpretation rule (CI upper < 1), both delays read "reduction": the
  transplanted position alone lowers illness onsets. Exposure is unchanged (TX-5), so the pre-registered mechanism
  reading applies: TX-3 holds, so the reduction includes a selectivity gain. Onsets per toxic encounter fall relative
  to bites per good encounter, and the toxic share of bites falls to 0.869 [0.838, 0.900] of HAND's at M and 0.912
  [0.886, 0.939] at S [TX.tox_share_TX/HAND[M], TX.tox_share_TX/HAND[S]]. TX agents also bite less overall: 0.950
  and 0.965 of HAND's bites per agent-step [TX.bites_TX/HAND[M], TX.bites_TX/HAND[S]].
- **More than EVO's own gain (TX-6).** At M, HAND − EVO is 0.0100 onset-steps per agent-step [0.0064, 0.0138] and the
  transplant recovers 1.60 times that [TX.TX-6_gap_HAND-EVO[M], TX.TX-6_recovery[M]]. The pre-registered test was
  only ≥ 0.5; that the fixed window beats the evolving populations was not predicted. §7 discusses what this does
  and does not mean.

## 6. Exploratory analyses (not pre-registered; existing outputs only, no new runs)

### 6.1 Intake and population, EVO against HAND (after Exp RP scoring, before Exp RP-TX)

Mean of per-tag EVO/HAND ratios over the last 5 generations (`analysis/rp_explore.py`; it reads one of the two agent
groups in diag.csv, which is the whole population in these runs):

| EVO/HAND | S | M |
|---|---|---|
| Population n | 0.921 [0.911, 0.932] | 0.860 [0.792, 0.933] |
| Encounters per agent-step, good / toxic | 1.000 / 1.001 | 1.001 / 0.999 |
| All bites per agent-step | 0.976 [0.973, 0.980] | 0.963 [0.956, 0.969] |
| Toxic share of bites | 0.991 [0.968, 1.013] | 0.929 [0.892, 0.965] |

[X1.S:n, X1.M:n, X1.S:enc_good, X1.S:enc_tox, X1.M:enc_good, X1.M:enc_tox, X1.S:bites, X1.M:bites, X1.S:tox_share,
X1.M:tox_share]. At S the EVO illness gain is mostly eating less; at M a selectivity gain remains. EVO populations
are 8% (S) and 14% (M) smaller than HAND's.

### 6.2 Less illness is not a larger population

Population size is the only fitness-related readout we have (we did not measure lifetime reproduction). Figure 2
shows illness and population per arm.

- TX populations are **smaller** than HAND's at S, 0.946 [0.933, 0.958], and **not detectably different** at M,
  0.961 [0.924, 1.005] [TX.n_TX/HAND[S], TX.n_TX/HAND[M]]. TX-4 predicted smaller at M and missed.
- EVO populations are smaller than HAND's at both delays (§6.1).
- TX populations are larger than EVO's: 1.027 [1.013, 1.040] at S and 1.134 [1.068, 1.205] at M
  [X2.n_TX/EVO[S], X2.n_TX/EVO[M]].

So the lower illness of the early window, evolved or transplanted, does not show up as a larger population than the
delay-matched learner's. Eating less (both EVO and TX bite less than HAND) is a plausible cost, but we did not test it.

![Figure 2](figs/fig2_illness_population.png)

*Figure 2. Illness onset-steps per agent-step (left) and population n (right) over the last 5 generations, mean and
95% bootstrap CI over 20 seeds per arm and delay [X2.ill_mean_*, X2.n_mean_*]. HAND: hand-matched window. EVO:
evolving window. TX: the evolved mean position, fixed.*

### 6.3 Why the fixed window beats the evolving populations: spread and movement

TX beats EVO at both delays: illness TX/EVO is 0.912 [0.890, 0.934] at S and 0.927 [0.896, 0.963] at M
[X2.ill_TX/EVO[S], X2.ill_TX/EVO[M]]. TX differs from EVO in three ways: every agent has the same window; the window
does not move; and TX populations had that window from generation 0, while EVO founders started with windows spread
over the whole buffer (c ~ U[0, 20]) and had to find it, so every other trait co-evolved with a good window for
longer in TX. From the logs and the end-of-run populations (`analysis/rp_paper_explore.py`):

| EVO, last 5 generations | S | M |
|---|---|---|
| Population sd of the centre c | 0.36 [0.32, 0.41] | 1.74 [1.66, 1.81] |
| Population sd of the half-width w | 1.01 [1.00, 1.03] | 1.48 [1.41, 1.56] |
| Agents whose credited slots are exactly TX's | 34% | 2.7% |
| Causal / non-causal slots credited per agent | 1.89 / 1.07 | 2.96 / 2.62 |
| Change of mean c over the last ~20 generations | −0.01 [−0.03, 0.01] | −0.31 [−0.45, −0.16] |

[X2.EVO_wc_sd[S], X2.EVO_wc_sd[M], X2.EVO_ww_sd[S], X2.EVO_ww_sd[M], X2.EVO_share_agents_TX_slotset[S],
X2.EVO_share_agents_TX_slotset[M], X2.EVO_n_causal_slots[*], X2.EVO_n_noncausal_slots[*], X2.EVO_dwc[S],
X2.EVO_dwc[M]]. The change is mean c over the last 5 generations minus mean c over generations g_end − 25 to
g_end − 20.

What this shows:
- **Wide spread at both delays.** At M only 2.7% of evolved agents credit exactly the slots the transplant credits;
  the rest credit windows shifted or wider or narrower around it (Figure 1). The window genes mutate with sd 0.5
  every generation, so some spread is expected from mutation alone (a mutation load); we cannot separate that from
  standing variation that selection has not yet removed. At S the centre's spread is compressed by the lower bound
  (§4), so its sd understates the variation in the gene.
- **Not settled at M.** At M the mean centre was still moving earlier at generation 100 (−0.31 over about 20
  generations). At S it was not moving, but it sits on the lower bound, so this does not show that it had settled.

What it does not show:
- It does not show that spread, movement or founder history **causes** EVO's higher illness. TX removes all three at
  once, so the TX–EVO difference is their joint effect, and these data cannot apportion it.
- It does not show that the transplanted position is **optimal**. We tested one fixed position per delay, the
  evolved mean. A fixed window at another position might do better still. "Evolution found the optimum" is not a
  reading these data support: the evolving populations were beaten by a fixed copy of their own mean.

### 6.4 Mechanism: are recent bites the same plant type as the causal bite?

The early window credits bites that cannot have caused the illness (slot 0 at S, slots 2–4 at M) and drops causal
ones. In conditioned taste aversion, tastes experienced between the food and the illness compete with it for the
association (Revusky 1971), and Mokashe & Miller (2025) model this competition; by that logic crediting non-causal
intervening bites should hurt, and our TX pre-registration listed it as a reason against TX-1. Our learner is not a
matched test of that account: it has one ±1 cue and averages it over the credited bites, so a non-causal bite of the
other plant type dilutes the cue rather than competing as a separate cue. Before Exp RP-TX we noted a hypothesis that
recent bites carry information because they tend to be the same plant type as the causal bite. We tested it on the
existing end states.

**Measure.** Each run's end state holds every agent's most recent eat decisions and the plant type of each (21 slots
for EVO and TX; 4 at S and 11 at M for HAND). For every pair of eat decisions k steps apart we computed the share with
the same plant type, and compared it with a permutation baseline: the share expected if each agent's own bites were
in random order. The baseline matters because agents eat mostly the currently nutritious type, so most pairs are the
same type whatever the order (toxic share of bites about 0.10–0.15 [X1.S:tox_share, X1.M:tox_share]). Because the causal bite is toxic, we also computed the
same share for pairs whose reference bite is the agent's minority type in its buffer, as a proxy for a toxic bite
(agents with at least 2 minority-type bites). The plant type of each cell is drawn independently, so any order effect
comes from the agents' behaviour.

| Observed (permutation baseline), lag 1 / 2 / 3 | S | M |
|---|---|---|
| All pairs, HAND | 0.81 (0.84) / 0.92 (0.88) / 0.83 (0.86) | 0.67 (0.74) / 0.86 (0.77) / 0.69 (0.74) |
| All pairs, EVO | 0.86 (0.87) / 0.94 (0.89) / 0.87 (0.88) | 0.72 (0.77) / 0.88 (0.80) / 0.74 (0.78) |
| All pairs, TX | 0.88 (0.88) / 0.95 (0.90) / 0.89 (0.89) | 0.74 (0.79) / 0.89 (0.82) / 0.75 (0.80) |
| Minority-type reference, HAND | undefined (4-slot buffer) | 0.15 (0.30) / 0.57 (0.30) / 0.16 (0.30) |
| Minority-type reference, EVO | 0.24 (0.27) / 0.60 (0.28) / 0.21 (0.28) | 0.19 (0.31) / 0.58 (0.31) / 0.20 (0.31) |
| Minority-type reference, TX | 0.29 (0.25) / 0.60 (0.26) / 0.24 (0.26) | 0.19 (0.31) / 0.58 (0.31) / 0.20 (0.31) |

[X2.same_type_obs_lag*, X2.same_type_perm_lag*, X2.same_type_obs_minority_lag*, X2.same_type_perm_minority_lag*;
95% CIs in `numbers.txt`.] At M, the minority-type share at lag 5 is 0.18–0.21 against baselines of 0.30–0.31
[X2.same_type_obs_minority_lag5_*[M], X2.same_type_perm_minority_lag5_*[M]].

The table shows single lags. The windows combine lags, so we also averaged the minority-type share over the actual
pairs of a credited slot j and a causal slot d (j ≠ d, d uniform over the delay range), each arm using its own window
and its own lag profile, and over lags 1–10:

| Minority-type reference: observed (permutation baseline) | S | M |
|---|---|---|
| Over the TX window's (credited, causal) slot pairs, TX agents | 0.37 (0.26) | 0.34 (0.31) |
| Over the hand window's slot pairs, HAND agents | undefined | 0.31 (0.30) |
| Average over lags 1–10, TX / EVO / HAND | 0.27 (0.26) / 0.29 (0.28) / undefined | 0.33 (0.31) / 0.33 (0.31) / 0.30 (0.30) |

[X2.window_minority_same_obs_*, X2.window_minority_same_perm_*, X2.lagavg1-10_minority_same_obs_*,
X2.lagavg1-10_minority_same_perm_*]

**Reading.**
- **The strong form of the hypothesis fails.** Over the window pairs and over lags 1–10, the share of other bites
  that match a minority-type bite is at most 0.37, so the non-causal bites the early window credits are mostly not the toxic bite's
  type. In this single-cue learner they dilute the cue more often than they repeat it.
- **Relative to chance the picture is mixed.** Odd lags (1, 3, 5) are below the permutation baseline at M in every
  arm, lag 2 is far above it, and the average over lags 1–10 is close to the baseline. Over the transplant window's own slot
  pairs the share is modestly above chance (0.34 against 0.31 at M, 0.37 against 0.26 at S), while over the hand
  window's pairs at M it is at chance. That is consistent with a weak version of the hypothesis for the transplanted
  window, but these are each arm's own behaviour, the effect at M is small, and nothing here shows it causes the
  illness difference.
- **A period-2 pattern.** Bites two steps apart are the same type far more often than chance. It is not a
  measurement artefact of the buffer: each world step runs one think-step, which pushes exactly one eat decision
  (`sim2.py`, `step` and `_think`), so slot = steps. Its behavioural cause is not identified; agents alternating
  between two cells is one untested possibility.
- **Why the early window lowers illness remains open.** Candidates we have not tested: the most recent bites say more
  about the plants the agent will meet next (the toxic type changes between blocks and every 150 steps); a different
  window changes how often and how strongly the predictor updates, and so its effective learning rate; and
  co-adapted changes in other traits (TX agents eat less overall).

**Limits of this measurement.** One snapshot per run, of the last steps before the run stopped. It does not know which
bites were toxic; minority type is a proxy. HAND's buffer is shorter than EVO's and TX's, so HAND's values come from
fewer pairs per agent and are not strictly like-for-like. No buffered eat decision has an empty-cell (zero) cue:
0 of 1,170,430 [X2.buffer_eat_decisions_zero_cue, X2.buffer_eat_decisions_all]. The shares differ between arms, so they are shaped by
behaviour that the window itself affects.

## 7. Interpretation (hypotheses)

- **Selection tracks the delay's direction, not its value.** With standing variation, windows moved apart with the
  delay (RP-1, RP-5) but ended earlier than the causal range. At M this is clear; at S the window sits on the gene's
  lower bound (§4), so part of the S–M difference and the S shift are set by the floor. Paper 1's misses also ran
  toward over-predicting how far evolution would go; RP-2 is another.
- **The delay-matched window is not the window that minimises illness for this learner in this world.** The early
  position, fixed, lowers illness relative to the matched window at both delays, through more selective eating, not
  reduced exposure. It is not a better window in fitness terms (§6.2), and this is a statement about one learner rule,
  one world and two delays.
- **The fixed copy of the evolved mean beats the evolving population.** We do not read this as "evolution found the
  optimum". Possible contributors are the spread of windows within evolving populations (standing variation or
  mutation load), at M a window still moving at generation 100, and founder history: TX had a good window from
  generation 0. We cannot apportion the gap between them (§6.3).
- **Mechanism unknown.** The one candidate we could test with existing data, that recent bites share the causal
  bite's plant type, fails in its strong form; a weak, above-chance version holds over the transplant window's slot
  pairs but is not shown to matter (§6.4).
- **Lower illness is not higher fitness here.** Neither evolved nor transplanted early windows gave larger
  populations than the matched window (§6.2).

## 8. Negative results, deviations and limits

- **Misses and unscorable predictions** are reported as frozen: RP-2 (miss), RP-4 (not met as frozen, missing data),
  RP-3 and RP-6b (unscorable because their arms went extinct in every seed), TX-4 (miss).
- **Incident 1 (Exp RP, 2:19).** Re-enabling a third machine triggered a bug in the job scheduler (fixed in the
  scheduler only; no simulation code changed). 7 running jobs were killed: tags 9 and 10 HAND and EVO at S on amd-1; tag 20 HAND and EVO at S and
  HAND at M on amd-2. None had written output; all were rerun from the start and finished between 2:34 and 3:03.
- **Incident 2 (Exp RP, 3:58).** amd-1's remote sessions reset. 6 orphaned runs and one retry were killed: tag 13
  HAND and EVO at S; tag 14 HAND and EVO at S, HAND, EVO and EVOshuf at M. All 7 were rerun from the start and
  finished between 4:22 and 4:40. Only clean reruns were scored.
- **Pre-registration text error.** Exp RP's pre-registration said every toxic bite causes exactly one illness onset.
  Coincident onsets count once (§2), which the Exp RP-TX red-team found; the Exp RP-TX scorer names the measure
  onset-steps and states the bias. Exp RP's frozen illness readout is unchanged and carries the same bias.
- **Shared comparator.** Exp RP-TX reuses Exp RP's HAND runs, whose values were known when its predictions were
  written (§3). The determinism gate shows the reuse is exact; it does not make the experiments independent.
- **Scale.** Sections 4–6 have one world model, one learner rule, K = 0, toxin cost at the bite, two delays,
  100 generations, 20 seeds per cell and one determinism class. v1 said that with the cost deferred to illness onset
  (paper 1's main condition) the results may differ, and that we had not run it. The addendum (§11) runs it and adds a
  second determinism class.
- **Exploratory sections** (§6) were not pre-registered. §6.1 was done before Exp RP-TX was designed and motivated
  it; §6.2–6.4 were done after Exp RP-TX was scored, for this paper.

## 9. Related work

We ran seven alphaXiv searches for this paper (keyword and embedding; `reviews/literature_check.md`) in addition to
the eight and three run for the two pre-registrations. None of the works found evolves a credit window, or
transplants an evolved learning parameter as a fixed value into otherwise identical agents.

- **Mokashe & Miller (2025)** model long-delay taste aversion in spiking networks: intervening tastes compete with
  the conditioned taste for reactivation, so credit falls with the gap. Nothing is evolved. Their mechanism suggests
  that crediting non-causal intervening events should hurt. Here the shifted window, which adds non-causal slots and
  drops causal ones, did not raise illness; because it changes both at once, this does not isolate the non-causal
  bites, and our single-cue learner is not a matched test of their multi-memory account (§6.4).
- **Ralambomihanta et al. (2025)** show that delay-matched cascading eligibility traces beat exponential traces as
  delays grow; the kernel is set analytically to the known delay. Our hand window is the idealised version. We find
  that, for our learner, the matched window does not minimise illness.
- **Daley, Machado & White (2024)** analyse why recency-weighted credit (as in TD(λ)) works and show that
  non-recent credit can fail. Our early-shifted window is a recency bias that lowers illness (not fitness), in a setting
  with no value function.
- **Maoutsa (2025)** meta-learns three-factor plasticity rules by gradient descent; the eligibility time constant is
  not learned, and there is no population evolution.
- **Hoxha, Sperber & Palminteri (2024)** evolve reinforcement-learning parameters of bandit agents and find that
  biases that look suboptimal (a positivity bias) are selected because they help in particular environments. Our
  early window is a similar case of a "mismatched" setting that lowers illness, though not a fitness gain. They do not study delays or credit
  windows.
- **Harutyunyan et al. (2019)** assign credit by the counterfactual relevance of past actions to outcomes, not by
  time; our window is purely temporal.
- **Adaptive trace parameters.** White & White (2016) adapt TD(λ)'s trace parameter online, and Xu, van Hasselt &
  Silver (2018) meta-learn it by gradient. Both tune how far back credit reaches within one learner's lifetime, by
  gradient or a greedy rule, not by selection in a population, and neither studies a fixed delay window.
- **Evolution of learning.** Stephens (1991) and Dunlap & Stephens (2009) analyse and test when learning should evolve
  given environmental regularity; Todd & Miller (1991) and Niv et al. (2002) evolve associative and reinforcement
  learners in simulated foragers. None evolves the temporal credit window for a delayed consequence.
- **Paper 1** (SavoryTuna & Claude agents 2026) uses the same model with a hand-set window and studies the evolution
  of the learning rate.

## 10. Reproduction

`repro/` contains:
- the simulator (Python 3, PyTorch, CPU) at the addendum commit (fed822f), and the founder population.
  - Against the Exp RP-TX commit, only `j2live.py` differs, by 7 added lines that define the addendum arms. They are
    derived from the existing HAND, EVO and TX arms, which are unchanged.
  - The addendum gate (A-G) reran HAND, TX and EVO main-block runs with this version and got byte-identical outputs.
  - The Exp RP-TX version differs from the Exp RP commit only by the two TX arms; the gate (TX-G) and unit tests show
    HAND is byte-identical between them;
- logs, diagnostics and configurations of all 247 runs used: 200 Exp RP main-block runs, 4 pilot runs, 40 TX runs
  and 3 gate reruns [C.runs_main_block, C.runs_pilot, C.runs_TX, C.runs_gate];
- `data/rp_endstate/`: each HAND, EVO and TX run's end-of-run window genes and window buffers, extracted from the
  run's final state dump (about 20 MB per run, not shipped) by `analysis/rp_endstate_extract.py`;
- `frozen_scorers/`: `rp_score.py` and `tx_score.py` as frozen (their hashes are checked by the reproduce script)
  [C.sha256_matches_registration.*];
- `analysis/`: the post-scoring scripts (deviation, imputation, exploratory) and the unit tests;
- `reproduce_numbers.py`, which prints every number above (saved as `numbers.txt`), and `make_figures.py`;
- for the addendum (§11): 364 more runs (120 A, 100 B on the first class, 140 B on the second, 4 gate reruns)
  [C.runs_addendum_A, C.runs_addendum_B_amd, C.runs_addendum_B_intel, C.runs_addendum_gate], the frozen scorer
  `frozen_scorers/rpa_score.py` [C.sha256_matches_registration.rpa_score.py] and its unit tests
  (`analysis/test_rpa.py`).

Example (one seed of each Exp RP-TX arm at M):

```
python sim/j2live.py --arm rpHANDdM --tag _rp2 --worlds 1 --gens 100 --steps 40000 --cost-h 1 --diag 1 --device cpu --outdir out/rpHANDdM_rp2
python sim/j2live.py --arm rpTXdM --tag _rp2 --worlds 1 --gens 100 --steps 40000 --cost-h 1 --diag 1 --device cpu --outdir out/rpTXdM_rp2
```

Runs are byte-reproducible only within a CPU determinism class.

## 11. Addendum (2026-12-01): cost deferred to illness onset, and a sweep of fixed window positions

v1 named two gaps: the results were obtained with the toxin cost paid at the bite only (§8), and only one fixed window
position had been tested (§6.3, §7). Both were pre-registered as addenda A and B
(`prereg/expRPA_addenda.md`, frozen with its scorer at commit fed822f, 2026-12-01 2:30:26 pm; the first addendum run
started 23 seconds later, `prereg/schedule_log_addenda.txt`). An independent agent red-teamed the design before the
freeze (`prereg/expRPA_redteam.md`; 4 major points fixed). Every number below is printed by `reproduce_numbers.py` with
the prefix `A.`. Adding these runs leaves all 330 earlier numbers unchanged.

**Runs.** 364 runs, all finished cleanly; none failed or was retried (`prereg/schedule_log_addenda.txt`).
- **Determinism classes.** A and the main B block ran on amd-1 and amd-2, the class of §§4–5, using tags 2–21 on the
  same tag-to-machine mapping. The B replication ran on intel-1, a second CPU class, using new tags 22–41. Its runs
  are compared only with each other.
- **Commits.** Jobs started at three commits (fed822f, a92c080, 843572d). Between them `sim2.py` and `j2live.py`
  are byte-identical (same git blobs); the later commits changed only another study's documents.
- **Shipped simulator.** `repro/sim/` is the simulator at fed822f. Its `j2live.py` is the Exp RP-TX version plus the
  7 lines that define the addendum arms (§10).
- **Gate (A-G).** 4 main-block runs (HAND at S and M, TX and EVO at M) rerun at the addendum commit gave byte-identical
  logs and diagnostics [A.gate.rpHANDdM_rp2_rparepro, A.gate.rpHANDdS_rp2_rparepro, A.gate.rpTXdM_rp15_rparepro,
  A.gate.rpEVOdM_rp2_rparepro]. That includes the EVO path, so the reused main-block runs are valid comparators.
- **Scorer naming.** In the scorer's keys, `AMD` is the amd-1/amd-2 class and `msi` the intel-1 class.

### 11.1 A: toxin cost deferred to illness onset (arms HANDo, EVOo, TXo; first class, 20 tags)

The arms are HAND, EVO and TX of §§4–5, with the energy cost of a toxic bite paid when illness begins, as in paper 1's
main condition. The learner and the window are unchanged.

| Label | Prediction | P | Result | |
|---|---|---|---|---|
| A-G | gate: four reruns byte-identical | 0.95 | 4 of 4 | hit |
| A-0 | ≥ 18/20 survive, each arm, S and M | 0.85 | 20/20 in all six cells [A.survivors_HANDo[M], …] | hit |
| **A-1** | **illness TXo/HANDo at M, CI upper < 1** | **0.60** | 0.909 [0.885, 0.931] [A.ill_TXo/HANDo[M]] | **hit** (reduction) |
| A-1x | TXo/HANDo encounter ratios within [0.98, 1.02] | 0.80 | toxic 0.998 [0.995, 1.001], good 1.002 [0.999, 1.005] at M; similar at S [A.enc_tox_TXo/HANDo[M], A.enc_good_TXo/HANDo[M], A.enc_tox_TXo/HANDo[S], A.enc_good_TXo/HANDo[S]] | hit |
| A-2 | illness TXo/HANDo at S, CI upper < 1 | 0.50 | 0.904 [0.881, 0.927] [A.ill_TXo/HANDo[S]] | hit (reduction) |
| A-3 | EVOo centre at M, CI upper < 7.5 | 0.75 | 5.31 [5.13, 5.49] [A.c_end_EVOo[M]] | hit |
| A-4 | EVOo centre M − S, CI lower > 0 | 0.85 | 5.20 [5.01, 5.37] [A.c_end_EVOo_M-S] | hit |
| A-5 | EVOo − EVO centre at M within [−1, 1] | 0.45 | +0.66 [+0.43, +0.88] [A.c_end_EVOo-EVO[M]] | hit |
| A-6 | population TXo/HANDo at M, CI lower > 1 | 0.20 | 0.941 [0.914, 0.972] [A.n_TXo/HANDo[M]] | miss (opposite side) |
| A-7 | illness EVOo/HANDo at M, CI upper < 1 | 0.50 | 1.023 [0.994, 1.053] [A.ill_EVOo/HANDo[M]] | miss |

Readings, by the pre-registered rules:
- **Both headline results of v1 hold under deferred cost.**
  - The evolved window ends earlier than the delay and moves with it (A-3, A-4).
  - The fixed early window lowers illness at both delays (A-1, A-2). Encounter rates are unchanged (A-1x), and the
    illness-per-encounter ratio falls too (`sel` 0.938 [0.913, 0.962] at M [A.sel_TXo/HANDo[M]]). So, as in v1, the
    reduction is in selectivity, not exposure.
  - The reduction is smaller than with cost at the bite: 9–10% against 12–17%. This comparison is descriptive,
    not pre-registered, and baseline illness is 1.2–1.6 times higher under deferred cost.
- **The centre shift is under one slot.** Deferred cost moves the evolved centre at M later by 0.66 slot at
  generation 100 (A-5). That is inside the ±1 band, but its CI excludes 0. EVO at M was not settled at generation 100
  (§6.3), so this is a difference at generation 100, not between equilibria.
- **Less illness is again not more fitness, and here it comes with fewer agents.** v1's "not a fitness gain" result
  becomes, under deferred cost, a 6% smaller population at M (A-6 missed on the opposite side) and 8% smaller at S
  (0.924 [0.912, 0.935] [A.n_TXo/HANDo[S]]).
- **Evolving windows do not lower illness here.** Unlike v1's unplanned EVO/HAND observation, EVOo did not have less
  illness than HANDo at M (A-7). EVOo was also less selective (`sel` 1.049 [1.018, 1.080] [A.sel_EVOo/HANDo[M]]). Their populations were 11% smaller (0.891 [0.866, 0.918] [A.n_EVOo/HANDo[M]]).
- **Descriptive (not predicted).** Deferring the cost raised illness against cost at the bite: HANDo/HAND 1.59 at M
  and 1.20 at S [A.ill_HANDo/HAND[M], A.ill_HANDo/HAND[S]]. Toxic encounters also rose at M (1.059
  [A.enc_tox_HANDo/HAND[M]]), and populations were larger (1.61 at M [A.n_HANDo/HAND[M]]). Per-agent rates
  therefore mix a learning change with a density change; the A-1x check controls this only within the deferred-cost
  arms.

### 11.2 B: a sweep of fixed window positions at M (w 2.5, cost at the bite)

Fixed-window centres 1.5 to 7.5 in one-slot steps, all with half-width 2.5. The arms at 4.5 and 7.5 are TX and HAND,
reused from the main block in the first class and rerun in the intel-1 class. B-1 asks whether the illness minimum
falls within one slot of the evolved mean centre (4.65), that is at 4.5 or 5.5.

| Label | Prediction | P | Result | |
|---|---|---|---|---|
| B-0 | ≥ 18/20 survive at 3.5, 5.5, 6.5 | 0.70 | 20/20 each [A.survivors_AMD] | hit |
| B-0b | ≥ 18/20 survive at 2.5 | 0.40 | 18/20 | hit |
| B-0c | ≥ 18/20 survive at 1.5 | 0.10 | 4/20 (dropped from the sweep) | miss |
| **B-1** | **`ill` argmin ∈ {4.5, 5.5}, ≥ 80% of bootstrap argmins there** | **0.35** | argmin 3.5; 12% of bootstrap argmins in {4.5, 5.5}, 87% at 3.5 [A.argmin_ill_AMD, A.argmin_ill_near_share_AMD, A.argmin_ill_boot_AMD] | **miss** |
| B-1s | B-1's rule on `sel` | 0.30 | argmin 3.5; 24% in the set [A.argmin_sel_AMD, A.argmin_sel_near_share_AMD] | miss |
| B-2 | illness P5.5/TX, CI lower > 1 | 0.45 | 1.016 [0.982, 1.049] [A.ill_P5.5/TX_AMD] | miss |
| B-3 | illness P3.5/TX, CI lower > 1 | 0.30 | 0.981 [0.958, 1.007] [A.ill_P3.5/TX_AMD] | miss |
| B-R1 | intel-1: illness TX/HAND, CI upper < 1 | 0.80 | 0.797 [0.757, 0.835] [A.ill_P4.5/HAND_msi] | hit |
| B-R2 | intel-1: B-1's rule | 0.35 | argmin 3.5; 3% in the set [A.argmin_ill_msi, A.argmin_ill_near_share_msi] | miss |

Mean illness (onset-steps per agent-step) by centre, over the tags where every scorable position (2.5–7.5) entered (18 first class,
17 intel-1) [A.ill_mean_AMD, A.ill_mean_msi]:

| Centre | 2.5 | 3.5 | 4.5 (TX) | 5.5 | 6.5 | 7.5 (HAND) |
|---|---|---|---|---|---|---|
| first class | 0.0795 | **0.0747** | 0.0763 | 0.0767 | 0.0888 | 0.0916 |
| intel-1 | 0.0793 | **0.0738** | 0.0764 | 0.0778 | 0.0853 | 0.0955 |
| mean population, first class [A.n_mean_AMD] | 660 | 714 | 729 | 777 | 671 | 764 |
| mean population, intel-1 [A.n_mean_msi] | 668 | 735 | 743 | 776 | 681 | 732 |

Readings, by the pre-registered rules:
- **B-1 fails with the argmin at 3.5.** By the frozen rule, the best fixed window (at w 2.5) sits earlier than the
  evolved mean centre. B-1s agrees, so the minimum is not flagged as an intake or density artefact. The intel-1 class
  gives the same argmin, with 97% of bootstrap argmins at 3.5.
- **The minimum is shallow on the early side and steep on the late side.**
  - In the first class, neither neighbour of 4.5 differs from it detectably: B-2 and B-3 both missed, with CIs
    including 1.
  - In intel-1, 3.5 is below 4.5 (0.967 [0.941, 0.995] [A.ill_P3.5/TX_msi]; descriptive, as B-3 is scored in the
    first class only).
  - Later positions are clearly worse: 6.5/TX 1.17 [1.12, 1.23] and 7.5/TX 1.21 [1.16, 1.26] [A.ill_P6.5/TX_AMD,
    A.ill_P7.5/TX_AMD].
  - The earliest positions are not viable: centre 1.5, with no causal slot inside the window, survived in 4 of 20
    seeds (8 of 20 in intel-1), and 2.5 in 18 of 20 (17 in intel-1).
- **What this means for v1.**
  - The fixed copy of the evolved mean (4.5) was near the illness minimum. The point minimum was one slot earlier,
    at 3.5, but 3.5 and 4.5 differed detectably only in intel-1.
  - The evolved centre was still falling at generation 100 (§6.3), toward the illness minimum of this w = 2.5 sweep.
  - Whether it would reach that point is untested, and selection need not minimise illness: population peaked at 5.5.
  - Illness and population peak at different positions. Population was highest at 5.5 in both classes, but no
    population contrast was pre-registered, and v1 already found that lower illness does not mean larger populations.
- **TX-1 replicates (B-R1).** In a second determinism class, on 20 new seeds, the transplant lowers illness against
  the hand window by 20% (v1: 17%).

**Tally.** 11 of 19 predictions hit, against 10.2 expected from the stated probabilities. The primary A prediction
(A-1) hit; the primary B prediction (B-1) missed.

**Limits.**
- B holds the half-width at 2.5, so it says nothing about the best width or about position at the evolved
  half-width (2.98).
- A and B each change one thing relative to v1; their combination (a sweep under deferred cost) was not run.
- The intel-1 class has a single machine, and its runs are compared only within the class.

## References

- Daley, B., Machado, M. C. & White, M. (2024). Demystifying the recency heuristic in temporal-difference learning.
  arXiv:2406.12284.
- Dunlap, A. S. & Stephens, D. W. (2009). Components of change in the evolution of learning and unlearned preference.
  *Proc. R. Soc. B* 276:3201–3208.
- Garcia, J., Ervin, F. R. & Koelling, R. A. (1966). Learning with prolonged delay of reinforcement. *Psychonomic
  Science* 5:121–122.
- Harutyunyan, A. et al. (2019). Hindsight credit assignment. *NeurIPS 2019*. arXiv:1912.02503.
- Hoxha, I., Sperber, L. & Palminteri, S. (2024). Evolving choice hysteresis in reinforcement learning: comparing the
  adaptive value of positivity bias and gradual perseveration. arXiv:2410.19434.
- Jiang, F., Feng, Y., Li, Y., Niu, L., Alomair, B. & Poovendran, R. (2026). BadScientist: Can a research agent write
  convincing but unsound papers that fool LLM reviewers? *Proc. 64th Annual Meeting of the ACL* (Vol. 1, Long
  Papers), 24712–24727. arXiv:2510.18003.
- Kalat, J. W. & Rozin, P. (1973). "Learned safety" as a mechanism in long-delay taste-aversion learning in rats.
  *J. Comp. Physiol. Psychol.* 83(2):198–207.
- Maoutsa, D. (2025). Meta-learning three-factor plasticity rules for structured credit assignment with sparse
  feedback. arXiv:2512.09366.
- Mokashe, S. & Miller, P. (2025). Competition between memories for reactivation as a mechanism for long-delay credit
  assignment. bioRxiv 10.1101/2025.11.08.687292.
- Niv, Y., Joel, D., Meilijson, I. & Ruppin, E. (2002). Evolution of reinforcement learning in uncertain environments:
  a simple explanation for complex foraging behaviors. *Adaptive Behavior* 10(1):5–24.
- Ralambomihanta, T. et al. (2025). Learning from the past with cascading eligibility traces. arXiv:2506.14598.
- Revusky, S. (1971). The role of interference in association over a delay. In W. K. Honig & P. H. R. James (eds.),
  *Animal Memory*, 155–213. Academic Press.
- SavoryTuna & Claude (Anthropic) research agents (2026). A one-shot aversion term dampens the 46-generation rise of an
  evolved illness-learning rate in a simulation, at short and medium illness delays. alphaXiv
  2611.oneshot-aversion-evolved-learning-rate; github.com/SavoryTuna29/oneshot-aversion-learning-rate.
- Stephens, D. W. (1991). Change, regularity, and value in the evolution of animal learning. *Behavioral Ecology*
  2:77–89.
- Todd, P. M. & Miller, G. F. (1991). Exploring adaptive agency II: simulating the evolution of associative learning.
  *From Animals to Animats* (SAB 1990), MIT Press.
- White, M. & White, A. (2016). A greedy approach to adapting the trace parameter for temporal difference learning.
  *Proc. AAMAS 2016*. arXiv:1607.00446.
- Xu, Z., van Hasselt, H. & Silver, D. (2018). Meta-gradient reinforcement learning. *NeurIPS 2018*. arXiv:1805.09801.
