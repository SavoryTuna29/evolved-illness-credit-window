The revision fixes 12 of the 13 findings and partly fixes #8. The new §6.4 code is correct and its table matches `numbers.txt`. But the conclusion drawn from that table picks the lags that fit it.

## 1. Resolution of the 13 findings

| # | Status | Evidence |
|---|---|---|
| 1 | RESOLVED | Redone with a permutation baseline and minority-type conditioning (l.309–329). The draft-1 abstract claim is gone (l.44–46). See new MAJOR A. |
| 2 | RESOLVED | The expected-match measure has been removed from the paper and the script. |
| 3 | RESOLVED | Founder history is now stated at l.264–267, l.292–293, l.361–362 and in the abstract (l.43–44). |
| 4 | RESOLVED | The floor at S is disclosed at l.173–176, l.286–289, l.289 and l.352–353; 0.8827 matches `numbers.txt`:158. The RP-1 table row (l.155) is unqualified, but §7 qualifies it. |
| 5 | RESOLVED | l.355–357 |
| 6 | RESOLVED | l.73–74, l.310, l.345–346 |
| 7 | RESOLVED | l.29–31 (0/20 survival in all three arms matches `numbers.txt`) and l.119–121 |
| 8 | PARTLY | l.75 says the buffer holds eat decisions. The "0 of 1,170,430 zero cues" check appears only in the authors' response, not in the paper. I could not run it (unverified). |
| 9 | RESOLVED | l.9–10, l.123–126 |
| 10 | RESOLVED | Single-cue limit stated at l.76–77, l.303–305, l.397–398; new references at l.413–418 and l.73. |
| 11 | RESOLVED | The sentence was removed. |
| 12 | RESOLVED | The measure was removed; the docstring (l.11–17) now matches `same_type()`. |
| 13 | RESOLVED | Undercount labelled analytic (l.105); pilot at M only (l.127); generation count attributed to the pre-registration (l.120–121; the pre-registration's wording is unverified). |

## 2. The §6.4 analysis

- **Pair counting:** `both = b[:, :-k] & b[:, k:]` counts pairs of eat decisions k slots apart. The observed share and its baseline are both weighted by pairs, so they are consistent.
- **All-pairs baseline:** (n0(n0−1)+(B−n0)(B−n0−1))/(B(B−1)) is the exact chance that two given eaten positions match under a random reordering of that agent's bites. Correct.
- **Minority-referenced pairs:**
  - Counting both orientations (`ra`, `rb`) treats every minority bite as a reference once per partner. A pair of two minority bites counts twice, which matches the ordered-pair baseline (n_min−1)/(B−1). Correct.
  - Restricting to n_min ≥ 2 and dropping ties applies to both the observed share and the baseline, so it is unbiased within the selected agents.
- **Table vs `numbers.txt`:** all 33 cells match, as do the lag-5 ranges (0.18–0.21 against 0.30–0.31) and the "0.57–0.60" figure.
- **Limits** are stated at l.344–347: one snapshot per run, minority type as a proxy for toxic, unequal buffer lengths.

## 3. New findings

**MAJOR A: the "not supported" reading picks out the odd lags (abstract l.45–46; l.332–335).**
- At lag 2 the minority-referenced share is about twice chance (0.57–0.60 against 0.26–0.31). At lag 10 it is also above chance (0.31–0.36 against 0.29–0.32).
- The window/causal pairs the hypothesis is about span lags 0–8 at M (TX credits slots 2..7, the causal slots are 5..10), which mixes odd and even lags.
- So "the bite one step away is the same type less often than chance" is true but one-sided. "Crediting them mostly dilutes the cue" is not shown.
- Fix:
  - Report the share over the actual (credited non-causal slot, causal slot) pairs, or averaged over lags 1–10.
  - Rephrase the abstract to "near chance on average, with a strong alternating pattern". "Not supported" probably survives that.

**MINOR B: the period-2 pattern could be a measurement artefact (l.336–338).**
- It appears even in the all-pairs rows (HAND S lag 2 is 0.92 against 0.88, and the odd lags sit below chance).
- The buffer is pushed once per "think-step" (`sim2.py:1371–1373`). If think-steps and world steps do not match one to one, the paper's "slot = delay" assumption is affected.
- "Agents alternating between two cells" is a guess.
- Fix: confirm one push per world step, and check the alternation against the position logs.

**MINOR C: the overshadowing claim is too strong (l.397–398).** "Crediting non-causal intervening events should hurt; here … it did not" does not follow, because TX also stops crediting causal slots 8–10 (M) and 3 (S). The comparison does not isolate the non-causal bites. Fix: "the shifted window, which adds non-causal and drops causal slots, did not hurt".

**NIT D: HAND at S is not "too few" (l.323), it is impossible.** A 4-slot buffer cannot hold two bites of a strict minority type (that needs B ≥ 5). Say "undefined" (the same applies to the code comment at `rp_paper_explore.py:39`).

**NIT E: version label (l.5).** It still reads "v1" although this is draft 2.

**NIT F: "a recency bias that helps" (l.403).** Add "lowers illness (not fitness)".

## 4. New references

These are unverified against the package: `reviews/literature_check.md` lists none of the seven added works. From recall, the details match the published works for:
- Kalat & Rozin 1973 (JCPP 83:198–207)
- White & White 2016 (AAMAS, arXiv:1607.00446)
- Xu et al. 2018 (arXiv:1805.09801)
- Stephens 1991 (Behav. Ecol. 2:77–89)
- Dunlap & Stephens 2009 (Proc. R. Soc. B 276:3201–3208)
- Niv et al. 2002 (Adaptive Behavior 10(1):5–24)
- Todd & Miller 1991 (SAB 1990)

The paper's statement that none of the searches found these works is accurate. They were added at review, not found by search.

## Verdict

Draft 2 addresses the review fully. The pre-registered results, the fitness caveat, the founder-history explanation and the S floor are now reported accurately and consistently across the abstract, §4, §6 and §7. I found no wrong numbers. The new `same_type()` is correct and matches `numbers.txt`. One substantive problem is left: the §6.4 reading (and the abstract) present the odd-lag deficit as if it were the whole result and pass over an equally strong even-lag excess, and the period-2 pattern needs to be ruled out as an artefact. Fix MAJOR A, ideally with a lag-weighted measure over the actual window and causal slots, add the zero-cue check to the paper, and the paper is ready to publish as a clearly labelled small-scale simulation study.

I could not run Python here, so I did not recompute the zero-cue count or the full lag profiles; those are marked unverified.
