# Build plan: bite, displacement and the placebo gate

Implements Steps 1 and 2 of `docs/research-plan.md`, plus its validation gate.
Steps 3 to 5 (reference checking, policy frontier, burden) get their own plan once the gate passes.

**Rules for every task**

- Test first. Real data only touches an estimator that already passes on simulated data.
- Raw pages are immutable and git-ignored. Nothing naming a person is committed; outputs are aggregates.
- `docs/analysis-plan.md` fixes the estimators before they run on the full data.
- One connection to arXiv, at least 3 seconds between requests.

| # | Module | Produces | Test that proves it |
|---|---|---|---|
| 1 | `harvest.py` | Raw OAI pages for 2022-01 to 2026-12-28, newest month first, resumable | Follows resumption tokens; skips finished months; restarts half-finished ones |
| 2 | `parse.py` | One row per paper: id, submitter, first-version time (UTC), authors, categories | Keeps newest copy of a duplicated id; keeps rows with missing submitter; author splitting handles affiliations and "and" |
| 3 | `panel.py` | Submitter-by-month counts under several definitions of "submitter" | Totals conserve papers; month boundary at UTC midnight |
| 4 | `simulate.py` | Fake arXiv with growth, seasons, heavy tails, mean reversion, and an optional cap with known rotation, deferral and loss | Without a cap nobody is bound; with one, shares match the inputs |
| 5 | `effects.py` | Above-cap ratio, seasonal counterfactual, missing papers, excess mass at two | Zero on no-policy data; recovers the true number on capped data |
| 6 | `displace.py` | Missing papers split into deferred, rotated and unaccounted | Recovers known shares; pure rotation is not reported as loss |
| 7 | `run.py` | Pseudo-cap estimates for every feasible month, the real estimate, tables and figures | Gate reported whichever way it falls |

**Inputs most likely to break this**

1. Shared names ("Wei Zhang") counted as one heavy submitter.
2. The submitter field changing when a co-author uploads a revision.
3. Papers near a month boundary (arXiv may count months in US Eastern time).
4. An incomplete final month (December 2026).
5. A bulk metadata update putting old papers in a recent window.
