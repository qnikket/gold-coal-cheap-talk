import numpy as np
import pytest
from goldcoal import displace, effects, simulate
from goldcoal.panel import mid, monthly

CAP_MONTH = mid("2026-10")


def run(seed, **kw):
    p, truth = simulate.simulate(seed=seed, people=20000, start="2023-01", cap_month=CAP_MONTH if kw else None, **{k: v for k, v in kw.items() if v is not None})
    return displace.add_links(p), truth


def test_submitter_links_to_the_right_author():
    a = ["p m nadolsky", "c p yuan"]
    assert displace.link_submitter("pavel nadolsky", a) == "p m nadolsky"
    assert displace.link_submitter("c p yuan", a) == "c p yuan"
    assert displace.link_submitter("somebody else", a) == ""


def test_prediction_ignores_who_clicked():
    p, _ = run(0)
    first = mid("2026-07")
    q = p.copy()
    q.loc[q.month >= first, ["submitter", "linked"]] = "x"
    assert (displace.predict(p, first, first + 5).pred == displace.predict(q, first, first + 5).pred).all()


def test_no_cap_gives_no_effect():
    T = [effects.effect(monthly(run(s)[0]), CAP_MONTH)["T"] for s in range(3)]
    assert abs(np.mean(T)) < 0.08, T


def test_heavy_month_selection_really_does_mean_revert_in_the_simulation():
    p, _ = run(1)
    n = p.groupby(["submitter", "month"]).size().unstack(fill_value=0)
    busy = n[mid("2026-08")] > 2
    assert n.loc[busy, mid("2026-09")].mean() < 0.6 * n.loc[busy, mid("2026-08")].mean()


@pytest.mark.parametrize("rot,dfr", [(0.0, 0.0), (0.6, 0.0), (0.3, 0.4)])
def test_cap_effects_and_shares_are_recovered(rot, dfr):
    miss, true, shares, dshare = [], [], [], []
    for s in range(3):
        p, t = run(s, rotate=rot, defer=dfr or None)
        removed = sum(t.values())
        miss.append(effects.effect(monthly(p), CAP_MONTH)["missing"].sum()); true.append(removed)
        shares.append(displace.rotation(p, CAP_MONTH)["rotated_share"] - t["rotated"] / removed)
        dshare.append((displace.deferral(p, CAP_MONTH, mid("2026-12"))["deferred"] - t["deferred"]) / removed)
    print(rot, dfr, np.sum(miss) / np.sum(true), shares, dshare)
    assert abs(np.sum(miss) / np.sum(true) - 1) < 0.2
    assert abs(np.mean(shares)) < 0.15, shares
    assert np.mean(dshare) < 0.08, dshare
