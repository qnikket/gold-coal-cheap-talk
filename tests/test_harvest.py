import gzip
from datetime import date
from goldcoal import harvest


def page(ids, token=None):
    recs = "".join(f"<record><id>{i}</id></record>" for i in ids)
    tok = f"<resumptionToken expirationDate='x'>{token}</resumptionToken>" if token else ""
    return f"<OAI-PMH><ListRecords>{recs}{tok}</ListRecords></OAI-PMH>".encode()


class FakeServer:
    def __init__(self, pages): self.pages, self.calls = pages, []
    def __call__(self, url):
        self.calls.append(url)
        return self.pages[len(self.calls) - 1]


def test_month_windows_run_newest_first_and_stop_at_snapshot():
    w = harvest.month_windows(date(2026, 10, 1), date(2026, 12, 28))
    assert w == [("2026-12-01", "2026-12-28"), ("2026-11-01", "2026-11-30"), ("2026-10-01", "2026-10-31")]


def test_follows_resumption_tokens_and_marks_window_done(tmp_path):
    srv = FakeServer([page([1, 2], "verb%3DListRecords%26skip%3D2"), page([3])])
    n = harvest.harvest_window(("2026-11-01", "2026-11-30"), tmp_path, fetch=srv, pause=0)
    assert n == 2
    assert "from=2026-11-01" in srv.calls[0] and "metadataPrefix=arXivRaw" in srv.calls[0]
    assert srv.calls[1].endswith("resumptionToken=verb%3DListRecords%26skip%3D2")
    d = tmp_path / "2026-11"
    assert gzip.decompress((d / "0001.xml.gz").read_bytes()) == page([3])
    assert (d / "_DONE").exists()


def test_finished_window_is_not_fetched_again(tmp_path):
    w = ("2026-11-01", "2026-11-30")
    harvest.harvest_window(w, tmp_path, fetch=FakeServer([page([1])]), pause=0)
    again = FakeServer([])
    harvest.harvest_window(w, tmp_path, fetch=again, pause=0)
    assert again.calls == []


def test_half_finished_window_restarts_clean(tmp_path):
    d = tmp_path / "2026-11"; d.mkdir()
    (d / "0007.xml.gz").write_bytes(gzip.compress(b"stale"))
    harvest.harvest_window(("2026-11-01", "2026-11-30"), tmp_path, fetch=FakeServer([page([1])]), pause=0)
    assert sorted(p.name for p in d.iterdir()) == ["0000.xml.gz", "_DONE"]


def test_empty_window_is_done_not_an_error(tmp_path):
    empty = b"<OAI-PMH><error code='noRecordsMatch'>none</error></OAI-PMH>"
    assert harvest.harvest_window(("2026-11-01", "2026-11-30"), tmp_path, fetch=FakeServer([empty]), pause=0) == 1


def test_other_server_errors_are_not_saved_as_success(tmp_path):
    bad = b"<OAI-PMH><error code='badResumptionToken'>expired</error></OAI-PMH>"
    try:
        harvest.harvest_window(("2026-11-01", "2026-11-30"), tmp_path, fetch=FakeServer([bad]), pause=0)
    except harvest.HarvestError:
        pass
    else:
        raise AssertionError("expected HarvestError")
    assert not (tmp_path / "2026-11" / "_DONE").exists()
