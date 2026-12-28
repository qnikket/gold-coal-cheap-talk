"""Where the missing papers went: rotated to a co-author, deferred, or unaccounted for."""
from collections import Counter

import numpy as np
import pandas as pd

from .effects import HORIZON, MAX_YEARS, PRE
from .panel import CAP, month_id, monthly

HISTORY = 12  # months of past submissions used to predict who would submit


def link_submitter(submitter: str, authors: list[str]) -> str:
    """The author-list entry that is the submitter ('' if none): exact name, else same surname and initial."""
    if submitter in authors:
        return submitter
    s = submitter.split()
    if s:
        for a in authors:
            w = a.split()
            if w and w[-1] == s[-1] and w[0][0] == s[0][0]:
                return a
    return ""


def add_links(papers: pd.DataFrame) -> pd.DataFrame:
    p = papers.copy()
    p["month"] = month_id(p.v1)
    p["linked"] = [link_submitter(s, a) for s, a in zip(p.submitter, p.authors)]
    return p


def predict(papers: pd.DataFrame, first: int, last: int) -> pd.DataFrame:
    """Papers in [first, last] with `pred`, chosen from history in the HISTORY months before `first`.

    Uses only the author list and the past, never who clicked submit on the paper itself.
    """
    hist = Counter(papers.linked[papers.month.between(first - HISTORY, first - 1) & papers.linked.ne("")])
    p = papers[papers.month.between(first, last)].copy()
    p["pred"] = [max(a, key=lambda x: hist.get(x, 0)) if a else "" for a in p.authors]  # ties -> earliest author
    return p


def _block(papers, c):
    return predict(papers, c - PRE, c + HORIZON - 1)


def attenuation(papers: pd.DataFrame, c: int) -> float:
    """Fall in X under predicted submitters per unit fall under actual ones, when above-cap papers are deleted by hand."""
    p = _block(papers, c)
    p = p[p.month < c]
    order = p.sort_values("v1").groupby(["month", "submitter"]).cumcount()
    cut = p[(order < CAP) | p.submitter.eq("")]
    drop = lambda unit: monthly(p, unit).X.sum() - monthly(cut, unit).X.sum()
    return drop("pred") / drop("submitter")


def rotation(papers: pd.DataFrame, c: int) -> dict:
    """Share of missing papers that reappear under a co-author's name."""
    months = set(papers.month.unique())
    need = lambda y: range(c - 12 * y - PRE - HISTORY, c - 12 * y + HORIZON)
    years = [y for y in range(1, MAX_YEARS + 1) if months.issuperset(need(y))]
    if not years:
        raise ValueError("no earlier year with a full history window")
    out = {}
    for unit in ("submitter", "pred"):
        dev = {}
        for y in [0, *years]:
            m = monthly(_block(papers, c - 12 * y), unit)
            pre = list(range(c - 12 * y - PRE, c - 12 * y))
            post = list(range(c - 12 * y, c - 12 * y + HORIZON))
            lx = np.log(m.X / m.B)
            dev[y] = (m, np.log(m.X[pre].sum() / m.B[pre].sum()), lx[post].to_numpy(), post)
        season = np.mean([dev[y][2] - dev[y][1] for y in years], axis=0)
        m, base, obs, post = dev[0]
        out[unit] = float(((np.exp(base + season) - np.exp(obs)) * m.B[post].to_numpy()).sum())
    a = attenuation(papers, c)
    return dict(missing=out["submitter"], missing_pred=out["pred"], attenuation=a, years=len(years),
                rotated_share=1 - (out["pred"] / a) / out["submitter"])


def early_gap(papers: pd.DataFrame, early_days: int = 2, last_day: int = 21) -> pd.DataFrame:
    """By month: early-days share of papers for people with 2+ last month minus those with exactly 1."""
    p = papers[papers.submitter.ne("")]
    n = p.groupby(["submitter", "month"]).size().rename("prev").reset_index()
    n["month"] += 1
    q = p[p.v1.dt.day <= last_day].merge(n, on=["submitter", "month"])
    q = q.assign(early=q.v1.dt.day <= early_days, high=q.prev >= CAP)
    s = q[q.high | q.prev.eq(1)].groupby(["month", "high"]).early.agg(["mean", "size"]).unstack()
    return pd.DataFrame(dict(gap=s["mean"][True] - s["mean"][False], n_high=s["size"][True], n_one=s["size"][False]))


def deferral(papers: pd.DataFrame, c: int, last: int) -> dict:
    """Papers pushed to days 1-2 of the next month (lower bound), from the first boundary after the cap starts."""
    g = early_gap(papers)
    base = g.gap[g.index <= c]                                # month c itself follows an uncapped month
    post = g.loc[c + 1:last]
    ex = post.gap - base.mean()
    return dict(excess=ex, sd_placebo=float(base.std()), deferred=float((ex * post.n_high).sum()))
