# Responses to the results-stage review of the addendum (`review_addendum_results.md`)

All findings were accepted. The reviewer's verdict was "publish after fixes".

| Finding | Change |
|---|---|
| M1: the shipped `j2live.py` could not run the addendum arms | `repro/sim/j2live.py` is now the fed822f version. It is the Exp RP-TX version plus 7 lines defining the addendum arms, which are derived from the HAND, EVO and TX arms; those arms are unchanged. Stated in §10, §11 (Runs) and `repro/README.md`. `sim2.py` and every other simulator file are identical between the two commits. |
| M2: the title understated a population cost | Title changed from "…lowers illness without enlarging populations: two pre-registered simulation experiments" to "…lowers illness while populations stay the same or shrink: two pre-registered simulation experiments and an addendum". Disclosed in the "Changes from v1" note. |
| m1: the abstract bullet led with good news and omitted misses | The bullet is rewritten. It now names which primary predictions hit and missed, gives both population costs (6% at M, 8% at S), includes A-7, gives A-5's +0.66 slot, and states 20% vs 17% for the replication. |
| m2: §11.2's "earlier optimum" overreached | Replaced with the reviewer's wording: the evolved centre is falling toward the illness minimum of this w = 2.5 sweep; whether it would reach it is untested; selection need not minimise illness (population peaked at 5.5). "Near, but not at" is replaced as suggested. |
| m3: version header and provenance box were stale | Version is now v2. The provenance box mentions the addendum, three scorer hashes, design- and results-stage red-teams, and two determinism classes. §8's scale bullet is updated. |
| m4: the 9–10% vs 12–17% comparison was unlabelled | Labelled descriptive and not pre-registered, with the higher baseline illness under deferred cost noted. |
| N1 | Table caption reads "every scorable position (2.5–7.5) entered"; intel-1's 2.5 count (17) is added. |
| N2 | "settles" is changed to "ends" in the A-3 reading and the abstract. |
| N3 | Covered by the m3 change to §8. |
| N4 | `msi` appears only as a frozen scorer key, as disclosed. |
