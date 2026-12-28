"""Run the pre-specified analysis and write aggregate results (no names) to results/."""
import argparse
import json
import math
from pathlib import Path

import pandas as pd

from . import displace, effects, parse
from .panel import CAP, label, mid, month_id, monthly

CAP_MONTH = mid("2026-10")
ML = {"cs.LG", "cs.AI", "cs.CL", "cs.CV", "stat.ML"}


def variants(p: pd.DataFrame) -> dict:
    """The samples fixed in docs/analysis-plan.md: name -> (papers, unit column, time zone)."""
    q = p.assign(name_group=p.submitter.where(p.submitter.eq(""), p.submitter + "|" + p.group))
    many = q.groupby("submitter").group.nunique()
    shared = set(many[many >= 3].index)
    return {
        "primary": (q, "submitter", "UTC"),
        "name_x_archive": (q, "name_group", "UTC"),
        "drop_shared_names": (q[~q.submitter.isin(shared)], "submitter", "UTC"),
        "drop_ml": (q[~q.primary.isin(ML)], "submitter", "UTC"),
        "eastern_time": (q, "submitter", "US/Eastern"),
    }


def one(m: pd.DataFrame, horizon: int) -> dict:
    e, pl = effects.effect(m, CAP_MONTH, horizon), effects.placebos(m, CAP_MONTH, horizon)
    b = effects.bunching(m, CAP_MONTH, horizon)
    P = m.P.loc[e["missing"].index]
    return dict(T=e["T"], pct_change=math.expm1(e["T"]), years=e["years"],
                missing_per_month=[round(float(v)) for v in e["missing"]], missing_share=float(e["missing"].sum() / (P.sum() + e["missing"].sum())),
                x_obs=[float(v) for v in e["x_obs"]], x_cf=[float(v) for v in e["x_cf"]],
                bunching=dict(excess_at_2=float(b["excess_at_2"].sum()), shortfall_above=float(b["shortfall_above"].sum()), ratio=b["ratio"]),
                gate=effects.gate(e["T"], pl))


def analyse(p: pd.DataFrame) -> tuple[dict, dict]:
    res, tables = {}, {}
    for name, (q, unit, tz) in variants(p).items():
        m = monthly(q, unit, tz)
        res[name] = {f"h{h}": one(m, h) for h in (3, 2)}
        if name == "primary":
            tables["monthly"] = m.rename(index=label)
            tables["placebos_h2"] = effects.placebos(m, CAP_MONTH, 2).rename(index=label).to_frame()
            tables["placebos_h3"] = effects.placebos(m, CAP_MONTH, 3).rename(index=label).to_frame()
            a, b = range(mid("2025-07"), mid("2025-10")), range(mid("2026-07"), mid("2026-10"))
            res["growth"] = effects.growth_split(m, a, b)
    d = displace.add_links(p)
    res["growth"]["newcomers"] = effects.newcomer_share(d, a, b)
    res["submitter_is_listed_author"] = float(d.linked.ne("").mean())
    res["rotation"] = {label(c): displace.rotation(d, c) for c in (CAP_MONTH, CAP_MONTH - 12, CAP_MONTH - 24)}
    f = displace.deferral(d, CAP_MONTH, int(d.month.max()))
    res["deferral"] = dict(excess_early_share={label(k): float(v) for k, v in f["excess"].items()}, sd_placebo=f["sd_placebo"], deferred=f["deferred"])
    tables["early_gap"] = displace.early_gap(d).rename(index=label)
    tables["first_day_hours"] = first_day_hours(d)
    return res, tables


def first_day_hours(d: pd.DataFrame) -> pd.DataFrame:
    """Papers by UTC hour on the 1st from people with 2+ papers the month before: shows when the monthly count resets."""
    n = d[d.submitter.ne("")].groupby(["submitter", "month"]).size().rename("prev").reset_index()
    n["month"] += 1
    q = d[d.v1.dt.day.eq(1)].merge(n[n.prev >= CAP], on=["submitter", "month"])
    t = q[q.month > CAP_MONTH - 12].groupby(["month", q.v1.dt.hour]).size().unstack(fill_value=0)
    return t.rename(index=label)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--raw", default="data/raw/oai"); a.add_argument("--out", default="results")
    a.add_argument("--papers", default="data/interim/papers.parquet")
    a = a.parse_args()
    f = Path(a.papers)
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        parse.build_papers(Path(a.raw)).to_parquet(f)
    p = pd.read_parquet(f)
    p["authors"] = [list(x) for x in p.authors]
    p = p[p.v1.ge("2022-01-01")]                      # older papers appear only because they were revised
    res, tables = analyse(p)
    out = Path(a.out); out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(res, indent=1))
    for k, t in tables.items():
        t.to_csv(out / f"{k}.csv")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
