"""Does arXiv's submitter field change when a paper is revised?

Compares the August 2020 public metadata dump with today's records for the same
2017-2019 papers. The dump lists every paper twice, so ids are de-duplicated.
"""
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from .displace import link_submitter
from .parse import norm_name

URL = "https://storage.googleapis.com/arxiv-dataset/metadata-v5/arxiv-metadata-oai.json"
SIZE, PARTS, OVERLAP = 4_503_980_272, 16, 200_000
ROW = re.compile(rb'"id": "(1[789]\d\d\.\d+)", "submitter": "((?:[^"\\]|\\.)*)"')


def _part(k):
    a, b = k * SIZE // PARTS, min((k + 1) * SIZE // PARTS + OVERLAP, SIZE - 1)
    req = urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return [(m[1].decode(), norm_name(m[2].decode("unicode_escape", "ignore"))) for m in ROW.finditer(r.read())]


def old_submitters() -> dict:
    with ThreadPoolExecutor(6) as ex:
        return dict(x for part in ex.map(_part, range(PARTS)) for x in part)


def compare(papers: pd.DataFrame, old: dict) -> dict:
    p = papers[papers.id.isin(old)].copy()
    p["old"] = p.id.map(old)
    changed = p.old.ne(p.submitter)
    to_coauthor = [bool(link_submitter(s, a)) and link_submitter(s, a) != link_submitter(o, a)
                   for s, o, a in zip(p.submitter, p.old, p.authors)]
    p["swapped"] = changed & pd.Series(to_coauthor, index=p.index)
    return dict(papers=len(p), name_changed=float(changed.mean()), now_a_different_coauthor=float(p.swapped.mean()))
