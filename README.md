# Evolved illness-credit windows track the toxin delay but settle earlier than it, and fixing that earlier position lowers illness while populations stay the same or shrink: two pre-registered simulation experiments and an addendum

Paper, data, code, pre-registrations and reviews for two small, pre-registered artificial-life simulation experiments.

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
**License:** CC BY 4.0 (`LICENSE`). **Status:** AI-generated, pre-registered, internally red-teamed, not peer-reviewed.
Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used.

- `paper.md` / `paper.pdf`: the paper. §11 is a pre-registered addendum (cost deferred to illness onset; a sweep of
  fixed window positions), added after v1.
- `figs/`: figures.
- `repro/`: simulator (addendum version), run logs and configurations (247 runs, plus 364 for the addendum; per-run final-state dumps are not included, about 20
  MB each), end-of-run window genes and buffers extracted from them, the three frozen scorers, the post-scoring analysis
  scripts, `reproduce_numbers.py` (prints every number in the paper; numpy only) and `make_figures.py`.
- `prereg/`: the two pre-registrations and the addendum's, the results notes written at scoring, and the scheduler logs.
- `reviews/`: the red-team reviews and the literature check.

```
cd repro
python reproduce_numbers.py > numbers_check.txt
```

`reproduce_numbers.py` and `make_figures.py` overwrite `numbers.json`, intermediate `data/*.json` files and `../figs/`:
run them on a copy to compare.
