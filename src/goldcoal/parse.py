"""Raw OAI pages -> one row per paper."""
import gzip
import re
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

A = "{http://arxiv.org/OAI/arXivRaw/}"
O = "{http://www.openarchives.org/OAI/2.0/}"
PHYSICS = ("astro-ph", "cond-mat", "gr-qc", "hep-", "nucl-", "physics", "quant-ph", "nlin")
_SPECIAL = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ß": "ss", "æ": "ae", "œ": "oe", "ı": "i"})


def norm_name(s: str) -> str:
    """Lower-case, accent-free, punctuation-free name; copes with TeX accents."""
    s = re.sub(r"\\([oOlLi])(?![a-zA-Z])", r"\1", s or "")      # {\o} -> o
    s = re.sub(r"\\[a-zA-Z](?=[\s{])|\\[^a-zA-Z]", "", s)       # \'a, \c{c} -> a, c
    s = s.replace("{", "").replace("}", "").lower().translate(_SPECIAL)
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", " ", s).strip()


def split_authors(s: str, limit: int = 50) -> list[str]:
    s = s or ""
    while True:  # affiliations can be nested: ((1) MIT, (2) Yale)
        t = re.sub(r"\([^()]*\)", " ", s)
        if t == s:
            break
        s = t
    names = (norm_name(x) for x in re.split(r",|;|:|\s+and\s+|\s*&\s+", s))
    return [n for n in names if n][:limit]


def archive_group(primary: str) -> str:
    if primary.startswith("cs."):
        return "cs"
    if primary.startswith("math"):
        return "math"
    return "physics" if primary.startswith(PHYSICS) else "other"


def iter_records(xml: bytes):
    for rec in ET.fromstring(xml).iter(O + "record"):
        x = rec.find(f".//{A}arXivRaw")
        if x is None:  # deleted record
            continue
        v = x.findall(A + "version")
        cats = (x.findtext(A + "categories") or "").split()
        yield dict(
            id=x.findtext(A + "id"),
            datestamp=rec.findtext(f"{O}header/{O}datestamp"),
            submitter=norm_name(x.findtext(A + "submitter")),
            v1=pd.Timestamp(v[0].findtext(A + "date")).tz_convert("UTC") if v else pd.NaT,
            n_versions=len(v),
            authors=split_authors(x.findtext(A + "authors")),
            primary=cats[0] if cats else "",
            categories=" ".join(cats),
            doi=x.findtext(A + "doi") or "",
            journal_ref=x.findtext(A + "journal-ref") or "",
            title=re.sub(r"\s+", " ", x.findtext(A + "title") or "").strip(),
        )


def parse_window(folder: Path) -> pd.DataFrame:
    return pd.DataFrame([r for f in sorted(Path(folder).glob("*.xml.gz")) for r in iter_records(gzip.decompress(f.read_bytes()))])


def build_papers(root: Path, workers: int = 4) -> pd.DataFrame:
    folders = sorted(p for p in Path(root).iterdir() if p.is_dir())
    unfinished = [p.name for p in folders if not (p / "_DONE").exists()]
    if unfinished:
        raise ValueError(f"windows not finished: {unfinished}")
    if workers == 1:
        parts = [parse_window(f) for f in folders]
    else:
        with ProcessPoolExecutor(workers) as ex:
            parts = list(ex.map(parse_window, folders))
    df = pd.concat([p for p in parts if len(p)], ignore_index=True)
    df = df.sort_values("datestamp", kind="stable").drop_duplicates("id", keep="last")
    df["group"] = df.primary.map(archive_group)
    return df.sort_values("v1").reset_index(drop=True)
