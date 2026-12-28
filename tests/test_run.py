import json
from goldcoal import run, simulate
from goldcoal.panel import mid


def test_full_analysis_passes_the_gate_only_when_there_is_a_cap():
    capped, truth = simulate.simulate(seed=3, start="2022-01", cap_month=mid("2026-10"), rotate=0.3, defer=0.3)
    res, tables = run.analyse(capped)
    assert res["primary"]["h2"]["gate"]["pass"] and res["primary"]["h2"]["T"] < -0.5
    assert res["primary"]["h2"]["bunching"]["ratio"] > 0.5
    text = json.dumps(res) + "".join(t.to_csv() for t in tables.values())
    assert "p12" not in text  # simulated names look like p123: none may leak into outputs
    quiet, _ = simulate.simulate(seed=3, start="2022-01")
    assert not run.analyse(quiet)[0]["primary"]["h2"]["gate"]["pass"]


def test_figures_render_from_saved_tables(tmp_path):
    from goldcoal import figures
    p, _ = simulate.simulate(seed=3, start="2022-01", cap_month=mid("2026-10"))
    res, tables = run.analyse(p)
    (tmp_path / "summary.json").write_text(json.dumps(res))
    for k, t in tables.items():
        t.to_csv(tmp_path / f"{k}.csv")
    figures.main(tmp_path)
    assert (tmp_path / "fig_above_cap.png").stat().st_size > 10_000 and (tmp_path / "fig_placebos.png").stat().st_size > 10_000
