# Responses to review 1 (red-team of draft 1)

Each finding was checked against the code and data before responding. Line numbers in the review refer to draft 1.

| # | Finding | Response |
|---|---|---|
| 1 | MAJOR: §6.4's chance level ignores selective eating; the reading may be backwards | Accepted. §6.4 is redone with a permutation baseline (each agent's own bites in random order) and a minority-type-conditioned share as a proxy for a toxic reference bite (`analysis/rp_paper_explore.py`, `same_type`). Result: at M, bites 1, 3 or 5 steps from a minority-type bite are the same type less often than chance in every arm; at S the picture is mixed. The hypothesis is reported as not supported, and the abstract claim is removed. |
| 2 | MAJOR: the expected-match comparison used HAND's lag profile for both windows | Accepted. The expected-match measure is removed (it also inherited finding 1). |
| 3 | MAJOR: founder history is a third explanation for TX beating EVO | Accepted. Added to §6.3 (three differences; their joint effect cannot be apportioned), §7 and the abstract. |
| 4 | MAJOR: at S the centre sits on the lower clamp | Accepted. 88% of evolved agents at S have a centre gene ≤ 0 (`X2.EVO_share_c_at_floor[S]`). Stated in §4, §6.3 ("not moving" at S is not evidence of settling; the spread is compressed) and §7 (the S shift is partly a floor effect). |
| 5 | MINOR: "not the best window" overreaches | Accepted: "not the window that minimises illness", with the fitness caveat. The working note `prereg/expRP_RESULTS.md` keeps its original wording; the paper is the reference. |
| 6 | MINOR: HAND's buffer is not 21 slots | Accepted. §2 and §6.4 corrected; the like-for-like limit is stated, and HAND's minority-type share at S is reported as too few pairs. |
| 7 | MINOR: abstract overstates the single-shared-window extinction | Already changed before the review returned: the abstract now cites the main-block 0/20 survival of WIDE, EVOfar and EVOshuf; §3 says the shared-window collapse was a two-seed, 1,200-step smoke run. |
| 8 | MINOR: possible zero cues from empty-cell attempts | Checked: 0 of 1,170,430 buffered eat decisions have a zero cue, so no contamination. §2 notes that the buffer holds eat decisions. |
| 9 | MINOR: preregistration hashes cannot be checked from the package | Accepted. Said in the epistemic-status box and §3: only the scorer hashes are checkable here. |
| 10 | MINOR: related work | Accepted. The single-cue limitation is stated (§2, §6.4, §9); added White & White 2016, Xu et al. 2018, Stephens 1991, Dunlap & Stephens 2009, Todd & Miller 1991, Niv et al. 2002, Kalat & Rozin 1973. |
| 11 | NIT: "67–95%" mixes lags | Moot: that sentence is removed with finding 1. |
| 12 | NIT: docstring vs code for expected match | Moot: the measure is removed. |
| 13 | NIT: analytic undercount, pilot at M only, smoke generation count | Accepted: labelled analytic; pilot described as M only; the smoke generation count is attributed to the pre-registration. |
