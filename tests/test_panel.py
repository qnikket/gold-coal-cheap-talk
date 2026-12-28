import pandas as pd
from goldcoal import panel


def papers(rows):
    return pd.DataFrame([dict(id=str(i), submitter=s, v1=pd.Timestamp(t, tz="UTC"), primary="cs.LG", authors=[s]) for i, (s, t) in enumerate(rows)])


def test_month_changes_at_utc_midnight_and_can_be_moved_to_eastern():
    p = papers([("a", "2026-10-01 03:30")])
    assert panel.month_id(p.v1).tolist() == [2026 * 12 + 9]
    assert panel.month_id(p.v1, tz="US/Eastern").tolist() == [2026 * 12 + 8]


def test_monthly_counts_split_inside_and_above_the_cap():
    p = papers([("a", "2026-10-02")] * 5 + [("b", "2026-10-03")] * 2 + [("c", "2026-10-04")])
    m = panel.monthly(p).loc[2026 * 12 + 9]
    assert (m.P, m.N, m.N1, m.N2, m.N3p) == (8, 3, 1, 1, 1)
    assert (m.B, m.X) == (5, 3) and m.B + m.X == m.P


def test_blank_submitters_do_not_become_one_giant_submitter():
    m = panel.monthly(papers([("", "2026-10-02")] * 4 + [("a", "2026-10-02")])).iloc[0]
    assert m.X == 0 and m.P == 1


def test_month_labels_round_trip():
    assert panel.label(panel.mid("2026-10")) == "2026-10" and panel.label(panel.mid("2025-12")) == "2025-12"
