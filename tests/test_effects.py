import numpy as np
import pandas as pd
from goldcoal import effects
from goldcoal.panel import mid


def series(x, B=10_000, start="2022-01"):
    """Monthly frame with a given above-cap ratio path."""
    x = np.asarray(x, float)
    i = np.arange(mid(start), mid(start) + len(x))
    return pd.DataFrame(dict(B=B, X=x * B, P=(1 + x) * B, N=8000.0, N1=7000, N2=700 * np.ones(len(x)), N3p=300 * np.ones(len(x))), index=i)


def test_pure_seasonality_and_steady_growth_give_zero():
    t = np.arange(60)
    x = 0.03 * np.exp(0.02 * t + 0.2 * np.sin(2 * np.pi * t / 12))
    e = effects.effect(series(x), mid("2026-10"))
    assert abs(e["T"]) < 1e-9 and abs(e["missing"].sum()) < 1e-6 and e["years"] == 3


def test_known_drop_is_recovered_in_logs_and_papers():
    x = np.full(60, 0.05); x[57:] = 0.02
    e = effects.effect(series(x), mid("2026-10"))
    assert np.isclose(e["T"], np.log(0.4)) and np.allclose(e["missing"], 300)


def test_uses_only_years_that_exist_and_refuses_when_none_do():
    s = series(np.full(60, 0.05))
    assert effects.effect(s, mid("2023-10"))["years"] == 1
    try:
        effects.effect(s, mid("2022-10"))
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_placebos_never_touch_the_real_cap_period():
    t = effects.placebos(series(np.full(60, 0.05)), cap=mid("2026-10"))
    assert t.index.max() + 2 < mid("2026-10") and t.index.min() == mid("2023-04")


def test_gate_needs_quiet_octobers_and_the_most_extreme_estimate():
    pl = pd.Series(0.05, index=range(mid("2023-04"), mid("2026-08")))
    assert effects.gate(-0.9, pl)["pass"]
    loud = pl.copy(); loud[mid("2024-10")] = 0.4
    assert not effects.gate(-0.9, loud)["pass"]
    beaten = pl.copy(); beaten[mid("2024-03")] = -1.0
    assert not effects.gate(-0.9, beaten)["pass"]


def test_bunching_reports_excess_at_two_over_shortfall_above():
    s = series(np.full(60, 0.05))
    s.loc[mid("2026-10"):, "N2"] += 150; s.loc[mid("2026-10"):, "N3p"] -= 200
    b = effects.bunching(s, mid("2026-10"))
    assert np.allclose(b["excess_at_2"], 150) and np.allclose(b["shortfall_above"], 200)
    assert np.isclose(b["ratio"], 0.75)


def test_growth_split_adds_up():
    s = series(np.full(60, 0.05)); a, b = range(mid("2025-07"), mid("2025-10")), range(mid("2026-07"), mid("2026-10"))
    s.loc[list(b), "P"] *= 2; s.loc[list(b), "N"] *= 2 ** 0.75
    g = effects.growth_split(s, a, b)
    assert np.isclose(g["share_more_submitters"], 0.75) and np.isclose(g["share_more_per_submitter"], 0.25) and np.isclose(g["pct"], 1.0)


def test_newcomers_are_names_unseen_in_the_lookback():
    a, b = [mid("2025-07")], [mid("2026-07")]
    rows = [("old", mid("2024-01"))] + [("old", a[0])] * 2 + [("old", b[0])] * 2 + [("new", b[0])] * 2 + [("", b[0])]
    p = pd.DataFrame(rows, columns=["submitter", "month"])
    n = effects.newcomer_share(p, a, b)
    assert n == dict(before=0.0, after=0.5, share_of_growth=1.0)


def test_shorter_horizon_allows_later_placebos():
    s = series(np.full(60, 0.05))
    assert effects.placebos(s, horizon=2).index.max() == effects.placebos(s).index.max() + 1
