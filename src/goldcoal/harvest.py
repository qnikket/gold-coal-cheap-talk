"""Download arXiv metadata (arXivRaw format) as immutable raw pages.

arXiv serves records by *last-modified* date. A paper first posted in September
2025 may therefore turn up in any later window. Fetching the newest month first
means that once window M is finished, every paper first posted in M or later is
complete.
"""
import argparse
import gzip
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from calendar import monthrange
from datetime import date
from pathlib import Path

BASE = "https://oaipmh.arxiv.org/oai?"
PAUSE_SECONDS = 3.0  # arXiv asks for at most one request every three seconds
TOKEN = re.compile(rb"<resumptionToken[^>]*>([^<]+)</resumptionToken>")
ERROR = re.compile(rb"<error code=['\"](\w+)['\"]")


class HarvestError(RuntimeError):
    pass


def month_windows(start: date, snapshot: date) -> list[tuple[str, str]]:
    """Month-long (from, until) windows, newest first, the last cut at the snapshot."""
    out, y, m = [], snapshot.year, snapshot.month
    while (y, m) >= (start.year, start.month):
        end = min(date(y, m, monthrange(y, m)[1]), snapshot)
        out.append((date(y, m, 1).isoformat(), end.isoformat()))
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return out


def fetch(url: str, tries: int = 8) -> bytes:
    """GET with patience: honours Retry-After on 503 and backs off on dropped connections."""
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "metadata-research/0.1"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 20 * (attempt + 1))
            print(f"  HTTP {e.code}, waiting {wait}s", flush=True)
        except OSError as e:
            wait = 15 * (attempt + 1)
            print(f"  {e}, waiting {wait}s", flush=True)
        time.sleep(wait)
    raise HarvestError(f"gave up after {tries} tries")


def harvest_window(window, root: Path, fetch=fetch, pause: float = PAUSE_SECONDS) -> int:
    """Save every page of one window; return the page count. Finished windows are skipped."""
    folder = Path(root) / window[0][:7]
    done = folder / "_DONE"
    if done.exists():
        return int(done.read_text())
    folder.mkdir(parents=True, exist_ok=True)
    for stale in folder.glob("*.xml.gz"):  # tokens expire, so a partial window starts over
        stale.unlink()
    query = f"verb=ListRecords&metadataPrefix=arXivRaw&from={window[0]}&until={window[1]}"
    n = 0
    while query:
        body = fetch(BASE + query)
        err = ERROR.search(body)
        if err and err.group(1) != b"noRecordsMatch":
            raise HarvestError(f"{window}: {err.group(1).decode()}")
        (folder / f"{n:04d}.xml.gz").write_bytes(gzip.compress(body, 5))
        n += 1
        tok = TOKEN.search(body)
        query = None
        if tok:
            query = "verb=ListRecords&resumptionToken=" + urllib.parse.quote(tok.group(1).decode().strip(), safe="%")
        time.sleep(pause)
    done.write_text(str(n))
    return n


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", default="2022-01-01")
    p.add_argument("--snapshot", default="2026-12-28")
    p.add_argument("--root", default="data/raw/oai")
    a = p.parse_args()
    for w in month_windows(date.fromisoformat(a.start), date.fromisoformat(a.snapshot)):
        t = time.time()
        for attempt in range(3):  # an expired token restarts the month, not the whole run
            try:
                n = harvest_window(w, Path(a.root))
                break
            except HarvestError as e:
                print(f"{w}: {e}; retry {attempt + 1}", flush=True)
        else:
            raise SystemExit(f"window {w} failed three times")
        print(f"{w[0][:7]}: {n} pages, {time.time() - t:.0f}s", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
