#!/usr/bin/env python3
"""Local cache of official legal texts for agents.

Reads a JSON source list (id, title, jurisdiction, url, alt_urls, version_in_force, provisions, ...),
downloads the official text of each source, and stores per source and version:

    <cache>/<source-id>/<version-key>/raw.<ext>       the downloaded file, unchanged
    <cache>/<source-id>/<version-key>/text.txt        plain-text extraction
    <cache>/<source-id>/<version-key>/sections.json   section/article anchors -> line ranges in text.txt
    <cache>/<source-id>/<version-key>/meta.json       provenance (URL, HTTP headers, SHA-256, version)
    <cache>/<source-id>/index.json                    stored versions, latest, last check

Anchors are stable across versions: Estonian acts by paragraph (s37, s103-1 for section 103^1), EU acts by
article (art226, art2a), recital (rec47) and annex (annex-i).

Usage:
    python scripts/law_cache.py                     # download sources that are not cached yet
    python scripts/law_cache.py --check             # re-check every source: unchanged / changed / error
    python scripts/law_cache.py --check --older-than 30
    python scripts/law_cache.py --section ee-vat-act "s 37"
    python scripts/law_cache.py --list

Standard library only. Every request has a timeout; nothing stored is ever deleted.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import difflib
import glob
import hashlib
import html.parser
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCES = REPO_ROOT / "scripts" / "legal-sources.json"
DEFAULT_CACHE = REPO_ROOT / "knowledge" / "laws"
USER_AGENT = "bt-labs-law-cache/1.0"
TIMEOUT_SECONDS = 60
MAX_BYTES = 64 * 1024 * 1024
# Source ids and version keys become folder names; nothing else is accepted.
SAFE_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
ACCEPT = "application/xhtml+xml, text/html;q=0.9, application/xml;q=0.8, application/pdf;q=0.5, */*;q=0.1"


class FetchError(Exception):
    """A download failed; the message is meant for people."""


# ---------------------------------------------------------------------------------------------- HTTP


@dataclasses.dataclass
class Response:
    status: int
    url: str
    headers: dict[str, str]
    body: bytes


Fetcher = Callable[[str, dict[str, str]], Response]


def http_get(url: str, headers: dict[str, str], timeout: float = TIMEOUT_SECONDS) -> Response:
    """GET with a timeout. Returns 200 and 304 responses; raises FetchError for anything else."""
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise FetchError(f"{url}: only http and https URLs are fetched")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **headers})
    deadline = time.monotonic() + timeout * 5
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            chunks: list[bytes] = []
            size = 0
            while True:
                chunk = resp.read(1 << 16)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_BYTES:
                    raise FetchError(f"{url}: response larger than {MAX_BYTES} bytes")
                if time.monotonic() > deadline:
                    raise FetchError(f"{url}: download took longer than {timeout * 5:.0f} s")
                chunks.append(chunk)
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            expected = hdrs.get("content-length", "").strip()
            if expected.isdigit() and "content-encoding" not in hdrs and size != int(expected):
                raise FetchError(f"{url}: incomplete response ({size} of {expected} bytes)")
            return Response(resp.status, resp.geturl(), hdrs, b"".join(chunks))
    except urllib.error.HTTPError as err:
        if err.code == 304:
            return Response(304, url, {k.lower(): v for k, v in err.headers.items()}, b"")
        raise FetchError(f"{url}: HTTP {err.code} {err.reason}") from None
    except urllib.error.URLError as err:
        raise FetchError(f"{url}: cannot connect ({err.reason})") from None
    except http.client.IncompleteRead as err:
        raise FetchError(f"{url}: incomplete response ({len(err.partial)} bytes received)") from None
    except http.client.HTTPException as err:
        raise FetchError(f"{url}: HTTP protocol error ({type(err).__name__})") from None
    except TimeoutError:
        raise FetchError(f"{url}: timed out after {timeout:.0f} s") from None
    except OSError as err:
        raise FetchError(f"{url}: network error ({err})") from None


# ------------------------------------------------------------------------------------ text extraction

BLOCK_TAGS = {
    "p", "div", "br", "li", "ul", "ol", "tr", "table", "section", "article", "aside", "header", "footer",
    "h1", "h2", "h3", "h4", "h5", "h6", "dt", "dd", "dl", "blockquote", "pre", "hr", "title", "body",
}
SKIP_TAGS = {"script", "style", "button", "noscript", "svg", "head", "template"}
# Marks lines that sit inside a table (tables of contents, correlation tables). Section splitting ignores
# article headings there; the marker is removed before the text is stored.
TABLE_MARK = "\x01"


class _TextExtractor(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0
        self.table_depth = 0
        self.lang: str | None = None

    def _newline(self) -> None:
        self.parts.append("\n" + (TABLE_MARK if self.table_depth else ""))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "html" and self.lang is None:
            self.lang = attr.get("lang") or attr.get("xml:lang")
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if tag == "table":
            self.table_depth += 1
        if tag == "sup":
            self.parts.append("^")
        elif tag in ("td", "th"):
            self.parts.append(" ")
        elif tag in BLOCK_TAGS and "inline-element" not in (attr.get("class") or ""):
            self._newline()

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "br" and not self.skip_depth:
            self._newline()

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIP_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if tag == "table":
            self.table_depth = max(0, self.table_depth - 1)
        if not self.skip_depth and tag in BLOCK_TAGS:
            self._newline()

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)


def normalize_lines(text: str) -> str:
    lines = []
    for line in text.splitlines():
        marked = TABLE_MARK in line
        line = line.replace(TABLE_MARK, "")
        line = re.sub("[ \t\u00a0\u2002\u2003\u2009\u200b]+", " ", line).strip()
        line = re.sub(r"\^ +", "^", line)
        if line or (lines and lines[-1]):
            lines.append(TABLE_MARK + line if line and marked else line)
    return "\n".join(lines).strip() + "\n"


def html_to_text(raw: bytes, content_type: str = "") -> tuple[str, str | None]:
    """Return (plain text, declared document language or None)."""
    match = re.search(r"charset=([\w-]+)", content_type, re.I) or re.search(
        rb'<meta[^>]+charset=["\']?([\w-]+)', raw[:4096], re.I
    )
    charset = "utf-8"
    if match:
        found = match.group(1)
        charset = found.decode("ascii") if isinstance(found, bytes) else found
    try:
        markup = raw.decode(charset, errors="replace")
    except LookupError:
        markup = raw.decode("utf-8", errors="replace")
    parser = _TextExtractor()
    parser.feed(markup)
    parser.close()
    lang = parser.lang.lower()[:2] if parser.lang else None
    return normalize_lines("".join(parser.parts)), lang


def find_pdftotext() -> str | None:
    found = shutil.which("pdftotext")
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA")
    if local:
        pattern = os.path.join(local, "Microsoft", "WinGet", "Packages", "*oppler*", "**", "pdftotext.exe")
        matches = sorted(glob.glob(pattern, recursive=True))
        if matches:
            return matches[0]
    return None


def pdf_to_text(raw: bytes) -> tuple[str | None, str]:
    """Return (text or None, extraction status).

    Runs `pdftotext -layout` first. Official Journal PDFs are set in two columns, which -layout prints side
    by side, so article headings share lines with the other column. The reading-order extraction is used
    instead when it finds more sections.
    """
    tool = find_pdftotext()
    if not tool:
        return None, "pending: pdftotext not found (install Poppler), raw PDF stored"
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp, "in.pdf")
        pdf.write_bytes(raw)
        texts: dict[str, str] = {}
        for mode in ("-layout", "-raw"):
            out = Path(tmp, f"out{mode}.txt")
            try:
                subprocess.run([tool, mode, "-enc", "UTF-8", str(pdf), str(out)],
                               check=True, capture_output=True, timeout=180)
            except subprocess.TimeoutExpired:
                return None, "pending: pdftotext timed out"
            except subprocess.CalledProcessError as err:
                return None, f"pending: pdftotext failed ({err.stderr.decode(errors='replace').strip()[:200]})"
            texts[mode] = normalize_lines(out.read_text(encoding="utf-8", errors="replace"))
    if len(split_sections(texts["-raw"])) > len(split_sections(texts["-layout"])):
        return texts["-raw"], "ok (pdftotext -raw; -layout mixed the columns)"
    return texts["-layout"], "ok (pdftotext -layout)"


def kind_of(content_type: str, raw: bytes) -> str:
    ct = content_type.lower()
    if "pdf" in ct or raw[:5] == b"%PDF-":
        return "pdf"
    if "html" in ct or re.search(rb"<html|<div|<p[ >]", raw[:4096], re.I):
        return "html"
    if "xml" in ct or raw.lstrip()[:5] == b"<?xml":
        return "xml"
    if ct.startswith("text/"):
        return "txt"
    return "bin"


def extract_text(raw: bytes, content_type: str) -> tuple[str | None, str | None, str]:
    """Return (text, declared language, extraction status)."""
    kind = kind_of(content_type, raw)
    if kind == "pdf":
        text, status = pdf_to_text(raw)
        return text, None, status
    if kind in ("html", "xml"):
        text, lang = html_to_text(raw, content_type)
        return text, lang, "ok"
    if kind == "txt":
        return normalize_lines(raw.decode("utf-8", errors="replace")), None, "ok"
    return None, None, "pending: unknown content type " + (content_type or "(none)")


# ----------------------------------------------------------------------------------------- language

STOPWORDS = {
    "en": {"the", "of", "and", "to", "shall", "in", "or", "be", "by", "for", "with", "which", "this", "is"},
    "et": {"ja", "või", "ning", "on", "ei", "kui", "seaduse", "käesoleva", "lõike", "mis", "see", "tuleb"},
    "lt": {"ir", "arba", "yra", "kad", "šio", "dėl", "į", "su", "jei", "turi"},
    "es": {"de", "la", "el", "que", "los", "las", "por", "del", "y", "en", "se"},
    "fr": {"le", "les", "des", "et", "du", "est", "une", "dans", "pour", "au"},
    "de": {"der", "die", "und", "das", "des", "nicht", "ist", "dem", "den", "für"},
    "lv": {"un", "vai", "kas", "ar", "uz", "par", "tiek", "šā"},
}


def detect_language(text: str) -> str:
    words = re.findall(r"[^\W\d_]+", text[:400_000].lower())
    if not words:
        return "unknown"
    scores = {lang: sum(1 for w in words if w in stop) for lang, stop in STOPWORDS.items()}
    best = max(scores, key=lambda k: scores[k])
    ranked = sorted(scores.values(), reverse=True)
    if ranked[0] < 20 or ranked[0] < 1.5 * ranked[1]:
        return "unknown"
    return best


# ------------------------------------------------------------------------------------------ sections

RE_EE_SECTION = re.compile(r"^§\s*(\d+)(?:\s*\^\s*(\d+))?\s*\.(?:\s|$)")
RE_EU_ARTICLE = re.compile(r"^(?:▼\S+\s+)?Article\s+(\d+[a-z]*)\s*$", re.I)
RE_ANNEX = re.compile(r"^(?:▼\S+\s+)?ANNEX(?:\s+([IVXLC]+|\d+))?\s*$")
RE_RECITAL = re.compile(r"^\((\d+)\)(?:\s+\S|$)")
RE_STRUCTURE = re.compile(
    r"^(?:(?:CHAPTER|TITLE|SECTION|PART|Chapter|Division|Subdivision|Part)\s+[IVXLC\d]+\b"
    r"|\d+\.\s*(?:peatükk|jagu|jaotis|osa)\b)"
)


def recital_heading(lines: list[str], idx: int) -> str:
    """A recital number may sit alone in a table cell; use the following text as its heading."""
    words = " ".join(ln.lstrip(TABLE_MARK) for ln in lines[idx : idx + 4] if ln.strip(TABLE_MARK))
    return words[:80]


def split_sections(text: str) -> list[dict[str, object]]:
    """Split text into anchored sections. Line numbers are 1-based and inclusive.

    Lines starting with TABLE_MARK come from tables: they can hold recitals but never start an article.
    """
    lines = text.splitlines()
    sections: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    in_recitals = False
    seen_article = False

    def close(at: int) -> None:
        nonlocal current
        if current is not None:
            current["end_line"] = at
            sections.append(current)
            current = None

    def start(anchor: str, idx: int, heading: str) -> None:
        nonlocal current
        close(idx)
        current = {"anchor": anchor, "heading": heading, "start_line": idx + 1}

    for idx, line in enumerate(lines):
        if line.startswith(TABLE_MARK):
            line = line[1:]
            if in_recitals and (m := RE_RECITAL.match(line)):
                start(f"rec{m.group(1)}", idx, recital_heading(lines, idx))
            continue
        if m := RE_EE_SECTION.match(line):
            anchor = f"s{m.group(1)}" + (f"-{m.group(2)}" if m.group(2) else "")
            start(anchor, idx, line)
        elif m := RE_EU_ARTICLE.match(line):
            seen_article = True
            in_recitals = False
            nxt = next((ln for ln in lines[idx + 1 : idx + 4] if ln and not ln.startswith("▼")), "")
            start(f"art{m.group(1).lower()}", idx, f"{line} {nxt}".strip())
        elif m := RE_ANNEX.match(line):
            in_recitals = False
            start("annex" + (f"-{m.group(1).lower()}" if m.group(1) else ""), idx, line)
        elif line.rstrip(":").lower() == "whereas" and not seen_article:
            close(idx)
            in_recitals = True
        elif in_recitals and (m := RE_RECITAL.match(line)):
            start(f"rec{m.group(1)}", idx, recital_heading(lines, idx))
        elif RE_STRUCTURE.match(line):
            close(idx)
            if line.upper().startswith(("CHAPTER", "TITLE", "PART")):
                in_recitals = False
    close(len(lines))
    # A table of contents or correlation table repeats "Article 1" lines. The longest occurrence keeps the
    # plain anchor; the others get "~2", "~3" in document order.
    groups: dict[str, list[dict[str, object]]] = {}
    for sec in sections:
        groups.setdefault(str(sec["anchor"]), []).append(sec)
    for base, group in groups.items():
        if len(group) > 1:
            main = max(group, key=lambda s: int(s["end_line"]) - int(s["start_line"]))  # type: ignore[call-overload]
            n = 1
            for sec in group:
                if sec is not main:
                    n += 1
                    sec["anchor"] = f"{base}~{n}"
    return sections


def parse_provisions(text: str) -> list[str]:
    """Turn a human or anchor provision reference into candidate anchors.

    "s 103^1", "§ 103^1", "s103-1", "103^1" -> s103-1; "s 37(1)-(11)" -> s37; "s 52-56" -> s52, s56;
    "art 6(1)(a)", "Article 6" -> art6; "recital 47" -> rec47; "annex I" -> annex-i.
    """
    t = text.strip().lower()
    t = re.sub(r"\(written[^)]*\)", "", t)
    if m := re.match(r"^(?:rec(?:ital)?)\s*(\d+)", t):
        return [f"rec{m.group(1)}"]
    if m := re.match(r"^annex\s*-?\s*([ivxlc]+|\d+)?", t):
        return ["annex" + (f"-{m.group(1)}" if m.group(1) else "")]
    if m := re.match(r"^(?:art(?:icle)?\.?)\s*(\d+[a-z]?)\b", t):
        return [f"art{m.group(1)}"]
    if m := re.match(r"^(?:s|§|sec(?:tion)?\.?)\s+(\d+)\s*-\s*(\d+)\b(?!\s*\^)", t):
        return [f"s{m.group(1)}", f"s{m.group(2)}"]  # human range "s 52-56"
    if m := re.match(r"^(?:s|§|sec(?:tion)?\.?)?\s*(\d+)(?:\s*\^\s*(\d+)|-(\d+))?", t):
        sup = m.group(2) or m.group(3)
        return [f"s{m.group(1)}" + (f"-{sup}" if sup else "")]
    return []


# ------------------------------------------------------------------------------------ source handling

RT_ID = re.compile(r"riigiteataja\.ee/(?:public-api/api/v1/)?(en/)?(?:akt|eli)/(\d{9,12})(?:/|\?|$|/blob-html)")
RT_API = "https://www.riigiteataja.ee/public-api/api/v1/"


def expected_language(source: dict[str, object], url: str) -> str:
    if source.get("language"):
        return str(source["language"])
    if "riigiteataja.ee" in url:
        return "en" if re.search(r"riigiteataja\.ee/(?:public-api/api/v1/)?en/", url) else "et"
    return "en"


def candidate_urls(source: dict[str, object]) -> list[str]:
    urls = [str(source["url"])] + [str(u) for u in (source.get("alt_urls") or [])]
    extra = []
    for url in urls:
        celex = re.search(r"CELEX(?::|%3A)([0-9A-Z()-]+)", url, re.I)
        if "eur-lex.europa.eu" in url and celex:
            # EUR-Lex answers scripted clients with an empty 202; the Publications Office serves the same text.
            path = f"publications.europa.eu/resource/celex/{celex.group(1).upper()}"
            extra += [f"https://{path}", f"http://{path}"]
    return list(dict.fromkeys(urls + extra))


def _local_date(iso: str | None) -> str | None:
    """Riigi Teataja gives Tallinn midnight as UTC (21:00Z or 22:00Z the day before)."""
    if not iso:
        return None
    try:
        moment = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (moment + dt.timedelta(hours=3)).date().isoformat()


def _rt_metadata(lang_part: str, act_id: str, fetch: Fetcher) -> dict:  # type: ignore[type-arg]
    resp = fetch(f"{RT_API}{lang_part}akt/{act_id}?leiaKehtiv=true", {"Accept": "application/json"})
    try:
        data = json.loads(resp.body.decode("utf-8"))
        str(data["kehtivId"])
    except (ValueError, KeyError, TypeError) as err:
        raise FetchError(f"Riigi Teataja metadata for {act_id} unreadable ({err})") from None
    return data  # type: ignore[no-any-return]


def _rt_info(data: dict) -> dict[str, object]:  # type: ignore[type-arg]
    params = data.get("aktiParameetrid") or {}
    return {
        "act_id": str(data["kehtivId"]),
        "title_found": params.get("pealkiri"),
        "status_found": data.get("aktiStaatus"),
        "version_in_force": _local_date(params.get("kehtivuseAlgus")),
        "version_valid_until": _local_date(params.get("kehtivuseLopp")),
    }


def resolve_riigiteataja(url: str, fetch: Fetcher) -> tuple[str, dict[str, object]] | None:
    """Map a Riigi Teataja act URL to the full-text blob of the version in force today.

    Estonian texts: `?leiaKehtiv=true` returns the version in force. English translations do not move
    forward that way, so an expired translation is followed to its Estonian original, the original's
    current version, and that version's translation. When no current translation exists, the expired
    one is kept and a warning names the current Estonian version.
    """
    m = RT_ID.search(url)
    if not m or url.lower().endswith(".pdf"):
        return None
    lang_part, act_id = m.group(1) or "", m.group(2)
    data = _rt_metadata(lang_part, act_id, fetch)
    info = {"requested_act_id": act_id, **_rt_info(data)}
    if lang_part and data.get("aktiStaatus") != "KEHTIV" and data.get("tolkeSeosId"):
        original = _rt_metadata("", str(data["tolkeSeosId"]), fetch)
        orig = _rt_info(original)
        translation = original.get("tolkeSeosId")
        if translation and str(translation) != info["act_id"]:
            newer = _rt_info(_rt_metadata(lang_part, str(translation), fetch))
            if newer["status_found"] == "KEHTIV":
                info.update(newer)
        if info["status_found"] != "KEHTIV":
            info["warning"] = (f"English translation not in force (valid until {info['version_valid_until']}); "
                               f"Estonian version in force: {orig['act_id']} from {orig['version_in_force']}")
    return f"{RT_API}{lang_part}akt/{info['act_id']}/blob-html", info


def version_from_celex(url: str) -> str | None:
    m = re.search(r"0\d{4}[A-Z]\d{4}-(\d{4})(\d{2})(\d{2})", url)
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def read_json(path: Path) -> dict:  # type: ignore[type-arg]
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: object) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


@dataclasses.dataclass
class Result:
    source_id: str
    status: str  # stored | unchanged | changed | cached | error
    detail: str = ""
    meta: dict | None = None  # type: ignore[type-arg]


def _download(source: dict, url: str, fetch: Fetcher, cond: dict[str, str], resolve: bool) -> tuple:  # type: ignore[type-arg]
    """Download one candidate URL. Returns (response, extra meta, expected language)."""
    extra: dict[str, object] = {"url_requested": url}
    target = url
    if resolve:
        resolved = resolve_riigiteataja(url, fetch)
        if resolved:
            target, info = resolved
            extra.update(info)
    lang = expected_language(source, target)
    headers = {"Accept": ACCEPT, "Accept-Language": "eng, en;q=0.9" if lang == "en" else f"{lang}, en;q=0.5"}
    if cond.get("url") == target:
        if cond.get("etag"):
            headers["If-None-Match"] = cond["etag"]
        if cond.get("last_modified"):
            headers["If-Modified-Since"] = cond["last_modified"]
    resp = fetch(target, headers)
    extra["url_used"] = target
    if resp.status not in (200, 304):
        raise FetchError(f"{target}: HTTP {resp.status} (expected 200)")
    if resp.status == 200 and not resp.body:
        raise FetchError(f"{target}: HTTP {resp.status} with an empty body (likely a bot challenge)")
    return resp, extra, lang


def process_source(source: dict, cache: Path, fetch: Fetcher, check: bool, resolve: bool = True) -> Result:  # type: ignore[type-arg]
    sid = str(source["id"])
    folder = cache / sid
    index_path = folder / "index.json"
    index = read_json(index_path) if index_path.exists() else {"id": sid, "versions": []}
    latest_meta = None
    if index["versions"]:
        latest_meta = read_json(folder / index["latest"] / "meta.json")
        if not check:
            return Result(sid, "cached", f"latest {index['latest']}", latest_meta)

    cond = {}
    if latest_meta:
        cond = {"url": latest_meta.get("url_used"), "etag": latest_meta.get("etag"),
                "last_modified": latest_meta.get("last_modified")}
    errors: list[str] = []
    for url in candidate_urls(source):
        try:
            resp, extra, want_lang = _download(source, url, fetch, cond, resolve)
        except FetchError as err:
            errors.append(str(err))
            continue
        if resp.status == 304:
            index["last_checked"] = now_utc()
            folder.mkdir(parents=True, exist_ok=True)
            write_json(index_path, index)
            return Result(sid, "unchanged", f"HTTP 304 for {extra['url_used']} {extra.get('warning') or ''}".strip(),
                          latest_meta)
        content_type = resp.headers.get("content-type", "")
        text, declared, extraction = extract_text(resp.body, content_type)
        language = detect_language(text) if text else (declared or "unknown")
        if text and language != want_lang:
            errors.append(f"{extra['url_used']}: text is in '{language}', expected '{want_lang}'")
            continue
        sha = hashlib.sha256(resp.body).hexdigest()
        if latest_meta and latest_meta.get("sha256") == sha:
            index["last_checked"] = now_utc()
            write_json(index_path, index)
            return Result(sid, "unchanged",
                          f"same SHA-256 from {extra['url_used']} {extra.get('warning') or ''}".strip(), latest_meta)

        version = (extra.get("version_in_force") or version_from_celex(str(extra["url_used"]))
                   or source.get("version_in_force"))
        key = re.sub(r"[^A-Za-z0-9._-]", "-", f"{version or 'undated'}_{language}_{sha[:8]}")
        vdir = folder / key
        vdir.mkdir(parents=True, exist_ok=True)
        ext = {"pdf": ".pdf", "html": ".html", "xml": ".xml", "txt": ".txt"}.get(kind_of(content_type, resp.body), ".bin")
        (vdir / f"raw{ext}").write_bytes(resp.body)
        sections = split_sections(text) if text else []
        if text is not None:
            text = text.replace(TABLE_MARK, "")
            (vdir / "text.txt").write_text(text, encoding="utf-8")
        write_json(vdir / "sections.json", sections)
        found = {p: [a for a in parse_provisions(p) if any(s["anchor"] == a for s in sections)]
                 for p in source.get("provisions") or []}
        meta = {
            "id": sid,
            "title": source.get("title"),
            "jurisdiction": source.get("jurisdiction"),
            **extra,
            "url_final": resp.url,
            "http_status": resp.status,
            "http_date": resp.headers.get("date"),
            "etag": resp.headers.get("etag"),
            "last_modified": resp.headers.get("last-modified"),
            "content_type": content_type,
            "downloaded_at": now_utc(),
            "raw_file": f"raw{ext}",
            "size_bytes": len(resp.body),
            "sha256": sha,
            "language": language,
            "language_declared": declared,
            "extraction": extraction,
            "sections": len(sections),
            "version_in_force_list": source.get("version_in_force"),
            "version_in_force": version,
            "provisions_found": found,
            "previous_version": index.get("latest"),
            "failed_urls": errors,
        }
        meta.setdefault("version_valid_until", None)
        write_json(vdir / "meta.json", meta)
        status = "stored"
        if latest_meta:
            status = "changed"
            old_text = folder / index["latest"] / "text.txt"
            old = old_text.read_text(encoding="utf-8").splitlines() if old_text.exists() else []
            diff = difflib.unified_diff(old, (text or "").splitlines(), f"{index['latest']}/text.txt",
                                        f"{key}/text.txt", lineterm="", n=2)
            (vdir / f"diff_from_{index['latest']}.txt").write_text("\n".join(diff) + "\n", encoding="utf-8")
        if key not in index["versions"]:
            index["versions"].append(key)
        index["latest"] = key
        index["last_checked"] = now_utc()
        write_json(index_path, index)
        return Result(sid, status, f"{key} {meta.get('warning') or ''}".strip(), meta)
    return Result(sid, "error", " | ".join(errors) or "no URLs")


# ----------------------------------------------------------------------------------------------- CLI


def show_section(cache: Path, sid: str, provision: str, version: str | None) -> int:
    for value in (sid, version):
        if value is not None and not SAFE_KEY.match(value):
            print(f"error: invalid source id or version {value!r}", file=sys.stderr)
            return 2
    folder = cache / sid
    if not (folder / "index.json").exists():
        print(f"error: '{sid}' is not cached in {cache}; run law_cache.py first", file=sys.stderr)
        return 2
    index = read_json(folder / "index.json")
    key = version or index["latest"]
    vdir = folder / key
    if not vdir.is_dir():
        print(f"error: version '{key}' not found; stored: {', '.join(index['versions'])}", file=sys.stderr)
        return 2
    meta = read_json(vdir / "meta.json")
    sections = read_json(vdir / "sections.json")
    anchors = parse_provisions(provision)
    hits = [s for a in anchors for s in sections if s["anchor"] == a]
    if not hits:
        hint = ", ".join(s["anchor"] for s in sections[:15])
        print(f"error: no section {anchors or provision!r} in {sid} {key} "
              f"({len(sections)} sections; first: {hint})", file=sys.stderr)
        return 1
    text_path = vdir / "text.txt"
    if not text_path.exists():
        print(f"error: {sid} {key} has no extracted text (raw file only)", file=sys.stderr)
        return 2
    lines = text_path.read_text(encoding="utf-8").splitlines()
    print(f"# {meta.get('title')} | {key} | in force from {meta.get('version_in_force')}"
          f" until {meta.get('version_valid_until') or 'no end date'} | {meta.get('url_used')}")
    for s in hits:
        print(f"\n## [{s['anchor']}]")
        print("\n".join(lines[int(s["start_line"]) - 1 : int(s["end_line"])]).rstrip())
    return 0


def list_cache(cache: Path) -> int:
    if not cache.is_dir():
        print(f"cache is empty ({cache})")
        return 0
    for index_path in sorted(cache.glob("*/index.json")):
        index = read_json(index_path)
        print(f"{index['id']}: latest {index.get('latest')}, {len(index['versions'])} version(s), "
              f"last checked {index.get('last_checked')}")
    return 0


def is_stale(cache: Path, sid: str, days: int) -> bool:
    index_path = cache / sid / "index.json"
    if not index_path.exists():
        return True
    checked = read_json(index_path).get("last_checked")
    if not checked:
        return True
    age = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(checked)
    return age > dt.timedelta(days=days)


def main(argv: list[str] | None = None, fetch: Fetcher = http_get) -> int:
    ap = argparse.ArgumentParser(description="Cache official legal texts locally.")
    ap.add_argument("--sources", type=Path, default=DEFAULT_SOURCES, help="JSON source list")
    ap.add_argument("--cache", type=Path, default=DEFAULT_CACHE, help="cache folder (Git-ignored)")
    ap.add_argument("--only", nargs="+", metavar="ID", help="process only these source ids")
    ap.add_argument("--check", action="store_true", help="re-download and report unchanged/changed/error")
    ap.add_argument("--older-than", type=int, metavar="DAYS", help="with --check: only sources checked over DAYS ago")
    ap.add_argument("--no-resolve", action="store_true",
                    help="fetch the listed Riigi Teataja version instead of the one in force today")
    ap.add_argument("--section", nargs=2, metavar=("ID", "PROVISION"), help='print one provision, e.g. ee-vat-act "s 37"')
    ap.add_argument("--version", help="with --section: a stored version key instead of the latest")
    ap.add_argument("--list", action="store_true", help="list cached sources")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args(argv)
    if args.older_than is not None and not args.check:
        ap.error("--older-than needs --check")

    if args.section:
        return show_section(args.cache, args.section[0], args.section[1], args.version)
    if args.list:
        return list_cache(args.cache)
    try:
        sources = json.loads(args.sources.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"error: cannot read source list {args.sources}: {err}; pass one with --sources", file=sys.stderr)
        return 2
    bad = [str(s.get("id")) for s in sources if not SAFE_KEY.match(str(s.get("id", "")))]
    if bad:
        print(f"error: invalid source id(s): {', '.join(bad)}", file=sys.stderr)
        return 2
    if args.only:
        unknown = set(args.only) - {s["id"] for s in sources}
        if unknown:
            print(f"error: unknown source id(s): {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        sources = [s for s in sources if s["id"] in args.only]
    if args.check and args.older_than is not None:
        sources = [s for s in sources if is_stale(args.cache, s["id"], args.older_than)]
    args.cache.mkdir(parents=True, exist_ok=True)
    results = []
    for source in sources:
        try:
            result = process_source(source, args.cache, fetch, args.check, resolve=not args.no_resolve)
        except (OSError, ValueError, KeyError) as err:
            result = Result(str(source.get("id")), "error", f"{type(err).__name__}: {err}")
        results.append(result)
        if not args.json:
            print(f"{result.source_id}: {result.status} {result.detail}", flush=True)
    if args.json:
        print(json.dumps([{"id": r.source_id, "status": r.status, "detail": r.detail,
                           "language": (r.meta or {}).get("language"),
                           "version_in_force": (r.meta or {}).get("version_in_force"),
                           "version_valid_until": (r.meta or {}).get("version_valid_until"),
                           "provisions_found": (r.meta or {}).get("provisions_found"),
                           "warning": (r.meta or {}).get("warning")} for r in results],
                         ensure_ascii=False, indent=2))
    return 1 if any(r.status == "error" for r in results) else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main())
