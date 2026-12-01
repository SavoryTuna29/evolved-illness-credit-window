# Related-work check (gate G25) for the RP + RP-TX paper, 2026-12-01

Searches use alphaXiv's public discovery API (keyword and embedding modes, top 8 hits each, abstracts read). They
add to the 8 queries run for the Exp RP pre-registration and the 3 for Exp RP-TX (each pre-registration's §2).

| # | Mode | Query |
|---|---|---|
| 1 | keyword | evolution of eligibility trace time constant credit assignment |
| 2 | keyword | evolved learning window delayed reinforcement artificial life |
| 3 | keyword | conditioned taste aversion delay simulation evolution |
| 4 | keyword | overshadowing intervening stimuli long-delay learning |
| 5 | embedding | selection tunes the temporal credit-assignment window of a learning rule to the delay between action and consequence in evolving agents |
| 6 | embedding | an evolved learning parameter outperforms the hand-designed delay-matched setting when transplanted as a fixed value |
| 7 | embedding | crediting recent non-causal events improves avoidance learning because consecutive choices are correlated |

**Hits relevant enough to cite or differentiate** (the rest were LLM credit assignment, delayed-feedback control or
unrelated uses of "taste" and "aversion"):

- Hoxha, Sperber & Palminteri (2024), arXiv:2410.19434 (query 7). Read in full. A population evolutionary algorithm
  over five reinforcement-learning parameters (asymmetric learning rates, inverse temperature, choice-trace weight and
  rate) in two-armed bandits, 1,000 agents for 200 generations. A positivity bias is selected in most stable
  environments; perseveration less robustly. Their point that "biased" learners can be favoured is close in spirit to
  ours. No delayed outcomes, no credit windows, no transplant of an evolved value into otherwise identical agents.
- Ralambomihanta et al. (2025), arXiv:2506.14598 (query 5). Read in full for the Exp RP pre-registration.
  Delay-matched cascading traces, set analytically to the known delay. No evolution; mismatched windows not tested.
- Maoutsa (2025), arXiv:2512.09366 (query 5). Read for the Exp RP pre-registration. Meta-learned plasticity
  coefficients; the eligibility time constant is not a meta-parameter; no population evolution.
- Daley, Machado & White (2024), arXiv:2406.12284 (query 7). Read in full for the Exp RP-TX pre-registration.
  Theory of the recency heuristic in TD learning.
- Harutyunyan et al. (2019), arXiv:1912.02503 (query 7). Hindsight credit assignment: credit by the counterfactual
  relevance of past actions, not by time. Known work; differentiated, not read again.
- Paper 1 (our own; queries 3 and 5).
- Mokashe & Miller (2025), bioRxiv 10.1101/2025.11.08.687292: not returned by these queries; read in full for both
  pre-registrations and cited for the overshadowing contrast.

**Verdict: partially novel.** Evolving populations of learners with a heritable credit window, the finding that the
window settles earlier than the causal delay, and the fixed-position transplant test were not found in prior work.
The general themes (evolved learning parameters, credit assignment over delays, interference by intervening events)
are well studied. The search was not exhaustive: alphaXiv's index, 7 queries, top 8 hits each. Two classic sources
cited in the paper (Garcia, Ervin & Koelling 1966; Revusky 1971) come from background knowledge, not the search.

**Added after review 1** (from the reviewer's list and background knowledge, not from these searches; the two arXiv
IDs were checked against arxiv.org): Kalat & Rozin 1973; White & White 2016 (arXiv:1607.00446); Xu, van Hasselt &
Silver 2018 (arXiv:1805.09801); Stephens 1991; Dunlap & Stephens 2009; Todd & Miller 1991; Niv et al. 2002.
