"""Submitter-by-month counts. Months are integers (year*12 + month-1)."""
import pandas as pd

CAP = 2


def mid(label: str) -> int:
    y, m = label.split("-")
    return int(y) * 12 + int(m) - 1


def label(month: int) -> str:
    return f"{month // 12}-{month % 12 + 1:02d}"


def month_id(v1: pd.Series, tz: str = "UTC") -> pd.Series:
    t = v1.dt.tz_convert(tz)
    return t.dt.year * 12 + t.dt.month - 1


def monthly(papers: pd.DataFrame, unit: str = "submitter", tz: str = "UTC") -> pd.DataFrame:
    """One row per month: papers P, submitters N (N1, N2, N3p), papers inside (B) and above (X) the cap."""
    p = papers[papers[unit].ne("")]
    n = p.groupby([month_id(p.v1, tz).rename("month"), p[unit]], observed=True).size()
    g = lambda s: s.groupby(level="month").sum()
    return pd.DataFrame(dict(
        P=g(n), N=g((n > 0).astype(int)), N1=g((n == 1).astype(int)), N2=g((n == 2).astype(int)),
        N3p=g((n > 2).astype(int)), B=g(n.clip(upper=CAP)), X=g((n - CAP).clip(lower=0))))
