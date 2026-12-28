import gzip
import pandas as pd
from goldcoal import parse

REC = """<record><header><identifier>oai:arXiv.org:{id}</identifier><datestamp>{stamp}</datestamp></header>
<metadata><arXivRaw xmlns="http://arxiv.org/OAI/arXivRaw/"><id>{id}</id>{sub}
<version version="v1"><date>{v1}</date></version><version version="v2"><date>Mon, 02 Nov 2026 01:00:00 GMT</date></version>
<title>T</title><authors>{au}</authors><categories>{cats}</categories></arXivRaw></metadata></record>"""


def oai(*recs):
    return ('<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords>' + "".join(recs) + "</ListRecords></OAI-PMH>").encode()


def rec(id="2610.00001", stamp="2026-10-05", sub="<submitter>Ana Lima</submitter>", v1="Thu, 01 Oct 2026 03:30:00 GMT", au="Ana Lima", cats="cs.LG stat.ML"):
    return REC.format(id=id, stamp=stamp, sub=sub, v1=v1, au=au, cats=cats)


def test_names_are_normalised_across_accents_and_tex():
    assert parse.norm_name("C. Bal\\'azs") == "c balazs"
    assert parse.norm_name("Csaba Balázs") == "csaba balazs"
    assert parse.norm_name("J{\\o}rgen  O'Neil-Smith") == "jorgen o neil smith"


def test_author_lists_drop_affiliations_and_split_on_and():
    assert parse.split_authors("Ana Lima (1, 2), Bo Li and Cy Day ((1) MIT, (2) Yale and Co)") == ["ana lima", "bo li", "cy day"]
    assert parse.split_authors("Sandy Anderson") == ["sandy anderson"]  # 'and' inside a name


def test_record_fields_and_utc_first_version():
    r = next(parse.iter_records(oai(rec())))
    assert (r["id"], r["submitter"], r["primary"], r["n_versions"]) == ("2610.00001", "ana lima", "cs.LG", 2)
    assert r["v1"] == pd.Timestamp("2026-10-01 03:30", tz="UTC")


def test_missing_submitter_keeps_the_paper():
    r = next(parse.iter_records(oai(rec(sub=""))))
    assert r["submitter"] == ""


def test_newest_copy_of_a_duplicated_paper_wins(tmp_path):
    for w, r in {"2026-10": rec(), "2026-11": rec(stamp="2026-11-03", sub="<submitter>Bo Li</submitter>")}.items():
        (tmp_path / w).mkdir()
        (tmp_path / w / "0000.xml.gz").write_bytes(gzip.compress(oai(r)))
        (tmp_path / w / "_DONE").write_text("1")
    df = parse.build_papers(tmp_path, workers=1)
    assert len(df) == 1 and df.submitter.iloc[0] == "bo li"


def test_unfinished_windows_are_refused(tmp_path):
    (tmp_path / "2026-10").mkdir()
    (tmp_path / "2026-10" / "0000.xml.gz").write_bytes(gzip.compress(oai(rec())))
    try:
        parse.build_papers(tmp_path, workers=1)
    except ValueError as e:
        assert "2026-10" in str(e)
    else:
        raise AssertionError("expected ValueError")
