"""Counterfactuals, effects, bunching and the placebo gate (see docs/analysis-plan.md)."""
import numpy as np
import pandas as pd

from .panel import mid

HORIZON, PRE, MAX_YEARS = 3, 3, 3


def _pooled(num, den, months):
    return np.log(num.loc[months].sum() / den.loc[months].sum())


def counterfactual(num: pd.Series, den: pd.Series, c: int, horizon: int = HORIZON) -> tuple[pd.Series, int]:
    """Ratio num/den expected in months c..c+horizon-1 with no cap, and the number of earlier years used."""
    pre = lambda c0: list(range(c0 - PRE, c0))
    post = np.arange(c, c + horizon)
    have = set(num.index)
    years = [y for y in range(1, MAX_YEARS + 1) if have.issuperset([*pre(c - 12 * y), *(post - 12 * y)])]
    if not years or not have.issuperset([*pre(c), *post]):
        raise ValueError(f"not enough months around {c}")
    ratio = np.log(num / den)
    season = np.mean([ratio.loc[post - 12 * y].to_numpy() - _pooled(num, den, pre(c - 12 * y)) for y in years], axis=0)
    return pd.Series(np.exp(_pooled(num, den, pre(c)) + season), index=post), len(years)


def effect(m: pd.DataFrame, c: int, horizon: int = HORIZON) -> dict:
    cf, years = counterfactual(m.X, m.B, c, horizon)
    obs = (m.X / m.B).loc[cf.index]
    return dict(T=float(np.log(obs / cf).mean()), missing=(cf - obs) * m.B.loc[cf.index], x_obs=obs, x_cf=cf, years=years)


def placebos(m: pd.DataFrame, cap: int = mid("2026-10"), horizon: int = HORIZON) -> pd.Series:
    """T for every pseudo-cap month whose window ends before the real cap."""
    out = {}
    for c in m.index:
        if c + horizon - 1 < cap:
            try:
                out[c] = effect(m, c, horizon)["T"]
            except ValueError:
                pass
    return pd.Series(out, name="T")


def gate(T_real: float, placebo: pd.Series, octobers=("2023-10", "2024-10", "2025-10")) -> dict:
    oct_T = {o: float(placebo[mid(o)]) for o in octobers}
    quiet = all(abs(v) < abs(T_real) / 3 for v in oct_T.values())
    extreme = bool((placebo.abs() < abs(T_real)).all())
    return {"pass": quiet and extreme, "octobers_quiet": quiet, "most_extreme": extreme, "octobers": oct_T,
            "placebo_sd": float(placebo.std()), "n_placebo": len(placebo), "largest_placebo": float(placebo.abs().max())}


def bunching(m: pd.DataFrame, c: int, horizon: int = HORIZON) -> dict:
    cf2, _ = counterfactual(m.N2, m.N1, c, horizon)
    cf3, _ = counterfactual(m.N3p, m.N1, c, horizon)
    N1 = m.N1.loc[cf2.index]
    ex = m.N2.loc[cf2.index] - cf2 * N1
    sh = cf3 * N1 - m.N3p.loc[cf2.index]
    return dict(excess_at_2=ex, shortfall_above=sh, ratio=float(ex.sum() / sh.sum()))


def growth_split(m: pd.DataFrame, before: range, after: range) -> dict:
    """Log growth in papers = growth in submitters + growth in papers per submitter (monthly averages)."""
    P0, P1 = m.P[list(before)].sum(), m.P[list(after)].sum()
    N0, N1 = m.N[list(before)].sum(), m.N[list(after)].sum()
    total, ext = np.log(P1 / P0), np.log(N1 / N0)
    return dict(log_growth=float(total), pct=float(P1 / P0 - 1), share_more_submitters=float(ext / total),
                share_more_per_submitter=float(1 - ext / total))


def newcomer_share(papers: pd.DataFrame, before: range, after: range, lookback: int = 36) -> dict:
    """Papers from names with no submission in the previous `lookback` months, and their share of growth."""
    p = papers[papers.submitter.ne("")]
    def split(r):
        seen = set(p.submitter[p.month.between(r[0] - lookback, r[0] - 1)])
        now = p[p.month.isin(r)]
        return len(now), int((~now.submitter.isin(seen)).sum())
    (P0, new0), (P1, new1) = split(list(before)), split(list(after))
    return dict(before=new0 / P0, after=new1 / P1, share_of_growth=(new1 - new0) / (P1 - P0))
