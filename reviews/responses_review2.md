# Responses to review 2 (verification of draft 2)

| # | Finding | Response |
|---|---|---|
| 8 (PARTLY) | Zero-cue check only in the response | Added to §6.4 as a traced number: 0 of 1,170,430 buffered eat decisions have a zero cue (`X2.buffer_eat_decisions_zero_cue`). |
| A (MAJOR) | §6.4 reading picks the odd lags | Accepted. Added the minority-type share averaged over each window's actual (credited slot, causal slot) pairs with each arm's own lag profile, and over lags 1–10. Result: the strong form ("mostly the same type") fails, all shares ≤ 0.37; relative to chance the picture is mixed: at chance averaged over lags, modestly above chance over the TX window's pairs (0.34 vs 0.31 at M, 0.37 vs 0.26 at S), at chance over the hand window's pairs at M. Abstract, §6.4, §7 rewritten accordingly. |
| B (MINOR) | Period-2 pattern may be an artefact | Checked: `step()` calls `_think` once per world step, and `_think` runs the window update and pushes exactly one eat decision, so slot = steps and the pattern is behavioural. Stated in §6.4; the two-cell explanation is labelled an untested possibility. |
| C (MINOR) | Overshadowing claim too strong | Accepted: §9 now says the shifted window adds non-causal and drops causal slots at once, so it does not isolate the non-causal bites. |
| D (NIT) | HAND at S is undefined, not "too few" | Accepted (table and code comment). |
| E (NIT) | Version label "v1" | Kept: drafts are internal; v1 is the first public version. |
| F (NIT) | "a recency bias that helps" | Accepted: "lowers illness (not fitness)". |
| refs | New references unverified in the package | Recorded in `literature_check.md` as added after review, not found by search; the two arXiv IDs were checked. |
