"""A fake arXiv with known answers, used to test every estimator before it sees real data.

Calibrated to arXiv: about 3% of active submitters post three or more papers in a month,
about 4 papers per 100 sit above the cap, and someone with 3+ papers averages roughly half
a paper the next month. A few very common names are shared by many people, which leaves
about 2 papers per 100 "above the cap" even when everyone obeys it. Volume grows and has
seasons. Papers have teams; the lead usually clicks submit.
"""
import numpy as np
import pandas as pd

from .panel import CAP, mid
from .parse import archive_group


def simulate(seed=0, people=150_000, start="2023-01", end="2026-12", growth=0.012, season=0.15, heavy_growth=0.004,
             team_mean=2.5, lead_submits=0.85, shared_names=0.032, cap_month=None, rotate=0.0, defer=0.0):
    """Return (papers, truth). truth counts what happened to each paper above the cap."""
    rng = np.random.default_rng(seed)
    m0, m1 = mid(start), mid(end)
    base = rng.gamma(0.4, 0.08 / 0.4, people)                 # long-run papers per month, at the end date
    pool = rng.integers(0, people, (people, 6))               # each person's regular co-authors
    size = np.minimum(rng.poisson(team_mean, people), 6)      # 0 = always solo
    lead, month, time = [], [], []
    for t in range(m0, m1 + 1):
        k = t - m1                                            # <= 0: months before the end date
        shape = 1.5 * np.exp(-heavy_growth * k)               # bursts were milder in the past
        lam = base * rng.gamma(shape, 1 / shape, people) * np.exp(growth * k + season * np.sin(2 * np.pi * (t % 12) / 12))
        n = rng.poisson(lam)
        l = np.repeat(np.arange(people), n)
        lead.append(l); month.append(np.full(len(l), t)); time.append(rng.random(len(l)))
    lead, month, time = map(np.concatenate, (lead, month, time))
    n = len(lead)
    clicks_lead = rng.random(n) < lead_submits
    nteam = np.where(size[lead] > 0, rng.integers(1, np.maximum(size[lead], 1) + 1), 0)
    who = np.where(clicks_lead | (nteam == 0), lead, pool[lead, rng.integers(0, 6, n) % np.maximum(nteam, 1)])
    df = pd.DataFrame(dict(lead=lead, month=month, time=time, who=who, nteam=nteam))
    truth = dict(rotated=0, deferred=0, gone=0)
    if cap_month is not None:
        df = _impose_cap(df, cap_month, m1, rotate, defer, pool, rng, truth)
    alias = np.arange(people)
    common = rng.random(people) < shared_names                # about 60 people per common name
    alias[common] = rng.integers(0, max(people // 1900, 1), common.sum())
    name = np.array([f"p{i}" for i in range(people)])[alias]
    field = rng.choice(["cs.LG", "cs.DS", "math.CO", "hep-th", "econ.GN"], people, p=[.3, .15, .2, .25, .1])
    y, m = df.month // 12, df.month % 12 + 1
    begin = pd.to_datetime(dict(year=y, month=m, day=1), utc=True)
    out = pd.DataFrame(dict(
        id=np.arange(len(df)).astype(str), submitter=name[df.who],
        v1=begin + pd.to_timedelta(df.time * 28 * 86400, unit="s"),
        authors=[[name[l], *name[pool[l, :k]]] for l, k in zip(df.lead, df.nteam)], primary=field[df.lead], group=[archive_group(f) for f in field[df.lead]]))
    return out.sort_values("v1").reset_index(drop=True), truth


def _impose_cap(df, cap_month, last, rotate, defer, pool, rng, truth):
    keep = [df[df.month < cap_month]]
    queue = []
    for t in range(cap_month, last + 1):
        now = pd.concat([pd.DataFrame(queue, columns=df.columns), df[df.month == t]]).sort_values("time")
        used, rows, queue = {}, [], []
        for r in now.itertuples(index=False):
            if used.get(r.who, 0) < CAP:
                used[r.who] = used.get(r.who, 0) + 1
                rows.append(r); continue
            u = rng.random()
            mates = [a for a in (r.lead, *pool[r.lead, :r.nteam]) if used.get(a, 0) < CAP]
            if u < rotate and mates:
                a = mates[rng.integers(len(mates))]
                used[a] = used.get(a, 0) + 1
                truth["rotated"] += 1
                rows.append(r._replace(who=a))
            elif rotate <= u < rotate + defer:
                truth["deferred"] += 1
                queue.append(r._replace(month=t + 1, time=rng.random() * 0.03))  # first day of next month
            else:
                truth["gone"] += 1
        keep.append(pd.DataFrame(rows, columns=df.columns))
    return pd.concat(keep, ignore_index=True)
