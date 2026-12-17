"""Tests for scripts/law_cache.py. Local fixtures and a loopback HTTP server only; no network.

Run: python -B -m unittest discover -s scripts/tests -v
"""

from __future__ import annotations

import contextlib
import hashlib
import http.server
import io
import json
import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import law_cache as lc  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "law_cache"
RT_SOURCE = {
    "id": "ee-test-act",
    "title": "Test act",
    "jurisdiction": "EE",
    "url": "https://www.riigiteataja.ee/public-api/api/v1/akt/130062026129/blob-html",
    "alt_urls": ["https://www.riigiteataja.ee/akt/130062026129"],
    "version_in_force": "2026-10-01",
    "provisions": ["s 37(1)-(11)", "s 103^1 (written 1031 in the text)", "s 900"],
}
EU_SOURCE = {
    "id": "eu-test-directive",
    "title": "Test directive",
    "jurisdiction": "EU",
    "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32002L0058",
    "alt_urls": [],
    "version_in_force": None,
    "provisions": ["art 2a", "recital 2"],
}
RT_META_URL = "https://www.riigiteataja.ee/public-api/api/v1/akt/130062026129?leiaKehtiv=true"
RT_BLOB_URL = "https://www.riigiteataja.ee/public-api/api/v1/akt/130062026129/blob-html"
CELEX_URL = "https://publications.europa.eu/resource/celex/32002L0058"


def fixture(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


class FakeWeb:
    """Maps URLs to responses; records every request."""

    def __init__(self, routes: dict[str, lc.Response | Exception]) -> None:
        self.routes = routes
        self.requests: list[tuple[str, dict[str, str]]] = []

    def __call__(self, url: str, headers: dict[str, str]) -> lc.Response:
        self.requests.append((url, dict(headers)))
        route = self.routes.get(url)
        if route is None:
            raise lc.FetchError(f"{url}: HTTP 404 Not Found")
        if isinstance(route, Exception):
            raise route
        return route


def ok(body: bytes, content_type: str = "text/html", **headers: str) -> lc.Response:
    return lc.Response(200, "final-url", {"content-type": content_type, **headers}, body)


def rt_web(body: bytes, **headers: str) -> FakeWeb:
    return FakeWeb({
        RT_META_URL: ok(fixture("rt_meta.json"), "application/json"),
        RT_BLOB_URL: ok(body, "text/html", date="Mon, 14 Dec 2026 18:59:45 GMT", **headers),
    })


class CacheTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.cache = self.tmp / "laws"
        self.sources = self.tmp / "sources.json"
        self.sources.write_text(json.dumps([RT_SOURCE, EU_SOURCE]), encoding="utf-8")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_main(self, args: list[str], web: FakeWeb) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = lc.main(["--sources", str(self.sources), "--cache", str(self.cache), *args], fetch=web)
        return code, out.getvalue(), err.getvalue()

    def index(self, sid: str) -> dict:  # type: ignore[type-arg]
        return json.loads((self.cache / sid / "index.json").read_text(encoding="utf-8"))


class DownloadTests(CacheTestCase):
    def test_download_stores_raw_text_sections_and_meta(self) -> None:
        body = fixture("rt_act_v1.html")
        code, out, _ = self.run_main(["--only", "ee-test-act"], rt_web(body, etag='"v1"'))
        self.assertEqual(code, 0, out)
        self.assertIn("ee-test-act: stored", out)
        index = self.index("ee-test-act")
        vdir = self.cache / "ee-test-act" / index["latest"]
        self.assertTrue(index["latest"].startswith("2026-10-01_et_"))
        self.assertEqual((vdir / "raw.html").read_bytes(), body)
        meta = json.loads((vdir / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["sha256"], hashlib.sha256(body).hexdigest())
        self.assertEqual(meta["url_used"], RT_BLOB_URL)
        self.assertEqual(meta["etag"], '"v1"')
        self.assertEqual(meta["http_date"], "Mon, 14 Dec 2026 18:59:45 GMT")
        self.assertEqual(meta["version_in_force"], "2026-10-01")
        self.assertEqual(meta["version_valid_until"], "2026-12-31")
        self.assertEqual(meta["version_in_force_list"], "2026-10-01")
        self.assertEqual(meta["language"], "et")
        self.assertIn("downloaded_at", meta)
        self.assertEqual(meta["provisions_found"]["s 37(1)-(11)"], ["s37"])
        self.assertEqual(meta["provisions_found"]["s 103^1 (written 1031 in the text)"], ["s103-1"])
        self.assertEqual(meta["provisions_found"]["s 900"], [])
        anchors = [s["anchor"] for s in json.loads((vdir / "sections.json").read_text(encoding="utf-8"))]
        self.assertEqual(anchors, ["s1", "s37", "s103-1", "s104"])
        text = (vdir / "text.txt").read_text(encoding="utf-8")
        self.assertNotIn("history", text)  # Riigi Teataja menu buttons are skipped
        self.assertNotIn(lc.TABLE_MARK, text)

    def test_requests_send_language_and_resolve_current_version(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"))
        self.run_main(["--only", "ee-test-act"], web)
        self.assertEqual(web.requests[0][0], RT_META_URL)
        blob_headers = web.requests[1][1]
        self.assertTrue(blob_headers["Accept-Language"].startswith("et"))

    def test_second_run_without_check_reports_cached(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"))
        self.run_main(["--only", "ee-test-act"], web)
        calls = len(web.requests)
        _, out, _ = self.run_main(["--only", "ee-test-act"], web)
        self.assertIn("ee-test-act: cached", out)
        self.assertEqual(len(web.requests), calls)

    def test_eurlex_empty_202_falls_back_to_cellar_in_english(self) -> None:
        web = FakeWeb({
            EU_SOURCE["url"]: lc.Response(202, EU_SOURCE["url"], {"content-type": "text/html"}, b""),
            CELEX_URL: ok(fixture("eu_act.xhtml"), "application/xhtml+xml;charset=UTF-8"),
        })
        code, out, _ = self.run_main(["--only", "eu-test-directive"], web)
        self.assertEqual(code, 0, out)
        meta_dir = self.cache / "eu-test-directive" / self.index("eu-test-directive")["latest"]
        meta = json.loads((meta_dir / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["url_used"], CELEX_URL)
        self.assertEqual(meta["language"], "en")
        self.assertIn("HTTP 202", meta["failed_urls"][0])
        self.assertEqual(web.requests[1][1]["Accept-Language"], "eng, en;q=0.9")
        self.assertEqual(meta["provisions_found"], {"art 2a": ["art2a"], "recital 2": ["rec2"]})

    def test_wrong_language_is_rejected_and_next_url_used(self) -> None:
        source = dict(EU_SOURCE, url="http://publications.europa.eu/resource/cellar/x.0006.03/DOC_1",
                      alt_urls=[CELEX_URL])
        self.sources.write_text(json.dumps([source]), encoding="utf-8")
        web = FakeWeb({
            source["url"]: ok(fixture("eu_act_lt.xhtml"), "application/xhtml+xml"),
            CELEX_URL: ok(fixture("eu_act.xhtml"), "application/xhtml+xml"),
        })
        code, _, _ = self.run_main([], web)
        self.assertEqual(code, 0)
        meta_dir = self.cache / "eu-test-directive" / self.index("eu-test-directive")["latest"]
        meta = json.loads((meta_dir / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["url_used"], CELEX_URL)
        self.assertIn("'lt', expected 'en'", meta["failed_urls"][0])


def rt_json(act_id: int, status: str, start: str, end: str | None, translation: int | None) -> lc.Response:
    data = {"kehtivId": act_id, "aktiStaatus": status, "tolkeSeosId": translation,
            "aktiParameetrid": {"kehtivuseAlgus": start, "kehtivuseLopp": end, "pealkiri": "Act"}}
    return ok(json.dumps(data).encode(), "application/json")


class TranslationTests(CacheTestCase):
    EN = "https://www.riigiteataja.ee/public-api/api/v1/en/akt/"
    ET = "https://www.riigiteataja.ee/public-api/api/v1/akt/"

    def source(self) -> None:
        src = dict(RT_SOURCE, id="ee-en-act", url=f"{self.EN}504122020003/blob-html", alt_urls=[])
        self.sources.write_text(json.dumps([src]), encoding="utf-8")

    def test_expired_translation_moves_to_current_translation(self) -> None:
        self.source()
        web = FakeWeb({
            f"{self.EN}504122020003?leiaKehtiv=true": rt_json(504122020003, "KEHTINUD", "2020-12-13T22:00:00Z",
                                                              "2021-04-29T21:00:00Z", 104122020004),
            f"{self.ET}104122020004?leiaKehtiv=true": rt_json(104122026039, "KEHTIV", "2026-12-13T22:00:00Z",
                                                             None, 515122026001),
            f"{self.EN}515122026001?leiaKehtiv=true": rt_json(515122026001, "KEHTIV", "2026-12-13T22:00:00Z",
                                                             None, 104122026039),
            f"{self.EN}515122026001/blob-html": ok(fixture("eu_act.xhtml")),
        })
        code, out, _ = self.run_main(["--json"], web)
        self.assertEqual(code, 0, out)
        result = json.loads(out)[0]
        self.assertEqual(result["version_in_force"], "2026-12-14")
        self.assertIsNone(result["warning"])

    def test_expired_translation_without_successor_is_kept_with_warning(self) -> None:
        self.source()
        web = FakeWeb({
            f"{self.EN}504122020003?leiaKehtiv=true": rt_json(504122020003, "KEHTINUD", "2020-12-13T22:00:00Z",
                                                              "2021-04-29T21:00:00Z", 104122020004),
            f"{self.ET}104122020004?leiaKehtiv=true": rt_json(104122026039, "KEHTIV", "2026-12-13T22:00:00Z",
                                                             None, None),
            f"{self.EN}504122020003/blob-html": ok(fixture("eu_act.xhtml")),
        })
        code, out, _ = self.run_main(["--json"], web)
        self.assertEqual(code, 0, out)
        result = json.loads(out)[0]
        self.assertEqual(result["version_valid_until"], "2021-04-30")
        self.assertIn("Estonian version in force: 104122026039 from 2026-12-14", result["warning"])


class CheckTests(CacheTestCase):
    def test_check_unchanged_by_hash(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"))
        self.run_main(["--only", "ee-test-act"], web)
        first = self.index("ee-test-act")
        code, out, _ = self.run_main(["--check", "--only", "ee-test-act"], web)
        self.assertEqual(code, 0)
        self.assertIn("ee-test-act: unchanged", out)
        after = self.index("ee-test-act")
        self.assertEqual(after["versions"], first["versions"])
        self.assertGreaterEqual(after["last_checked"], first["last_checked"])

    def test_check_sends_conditional_request_and_accepts_304(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"), etag='"v1"', **{"last-modified": "Wed, 05 Feb 2025 15:31:18 GMT"})
        self.run_main(["--only", "ee-test-act"], web)
        web.routes[RT_BLOB_URL] = lc.Response(304, RT_BLOB_URL, {}, b"")
        _, out, _ = self.run_main(["--check", "--only", "ee-test-act"], web)
        self.assertIn("ee-test-act: unchanged HTTP 304", out)
        headers = web.requests[-1][1]
        self.assertEqual(headers["If-None-Match"], '"v1"')
        self.assertEqual(headers["If-Modified-Since"], "Wed, 05 Feb 2025 15:31:18 GMT")

    def test_check_changed_keeps_old_version_and_writes_diff(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"))
        self.run_main(["--only", "ee-test-act"], web)
        old_key = self.index("ee-test-act")["latest"]
        web.routes[RT_BLOB_URL] = ok(fixture("rt_act_v2.html"))
        _, out, _ = self.run_main(["--check", "--only", "ee-test-act"], web)
        self.assertIn("ee-test-act: changed", out)
        index = self.index("ee-test-act")
        self.assertEqual(len(index["versions"]), 2)
        self.assertNotEqual(index["latest"], old_key)
        self.assertTrue((self.cache / "ee-test-act" / old_key / "raw.html").exists())
        diff = (self.cache / "ee-test-act" / index["latest"] / f"diff_from_{old_key}.txt").read_text(encoding="utf-8")
        self.assertIn("-(1) Maksukohustuslane", diff)
        self.assertIn("viie päeva jooksul", diff)

    def test_check_error_keeps_stored_version_and_exits_nonzero(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"))
        self.run_main(["--only", "ee-test-act"], web)
        broken = FakeWeb({RT_META_URL: lc.FetchError(f"{RT_META_URL}: timed out after 60 s")})
        code, out, _ = self.run_main(["--check", "--only", "ee-test-act"], broken)
        self.assertEqual(code, 1)
        self.assertIn("ee-test-act: error", out)
        self.assertIn("timed out", out)
        self.assertEqual(len(self.index("ee-test-act")["versions"]), 1)

    def test_error_on_first_download_stores_nothing(self) -> None:
        code, out, _ = self.run_main(["--only", "eu-test-directive"], FakeWeb({}))
        self.assertEqual(code, 1)
        self.assertIn("eu-test-directive: error", out)
        self.assertIn("HTTP 404", out)
        self.assertFalse((self.cache / "eu-test-directive").exists())

    def test_older_than_skips_recently_checked_sources(self) -> None:
        web = rt_web(fixture("rt_act_v1.html"))
        self.run_main(["--only", "ee-test-act"], web)
        calls = len(web.requests)
        _, out, _ = self.run_main(["--check", "--older-than", "30", "--only", "ee-test-act"], web)
        self.assertEqual(out, "")
        self.assertEqual(len(web.requests), calls)


class SectionTests(CacheTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.run_main(["--only", "ee-test-act"], rt_web(fixture("rt_act_v1.html")))

    def test_section_prints_one_provision(self) -> None:
        for spelling in ("s 103^1", "§ 103^1", "s103-1", "103^1"):
            code, out, _ = self.run_main(["--section", "ee-test-act", spelling], FakeWeb({}))
            self.assertEqual(code, 0, spelling)
            self.assertIn("## [s103-1]", out)
            self.assertIn("eelneval nõusolekul", out)
            self.assertNotIn("§ 104.", out)
            self.assertNotIn("§ 37.", out)

    def test_section_missing_reports_error(self) -> None:
        code, _, err = self.run_main(["--section", "ee-test-act", "s 999"], FakeWeb({}))
        self.assertEqual(code, 1)
        self.assertIn("no section", err)

    def test_section_for_uncached_source(self) -> None:
        code, _, err = self.run_main(["--section", "nope", "s 1"], FakeWeb({}))
        self.assertEqual(code, 2)
        self.assertIn("not cached", err)

    def test_section_rejects_path_like_id_and_version(self) -> None:
        for args in (["--section", "../ee-test-act", "s 1"], ["--section", "ee-test-act", "s 1", "--version", "..\\x"]):
            code, _, err = self.run_main(args, FakeWeb({}))
            self.assertEqual(code, 2, args)
            self.assertIn("invalid", err)

    def test_older_than_without_check_is_refused(self) -> None:
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            lc.main(["--older-than", "30"], FakeWeb({}))


class ParsingTests(unittest.TestCase):
    def test_parse_provisions(self) -> None:
        cases = {
            "s 103^1 (written 1031 in the text)": ["s103-1"],
            "s103-1": ["s103-1"],
            "§ 7^1": ["s7-1"],
            "s 37(1)-(11)": ["s37"],
            "s 52-56": ["s52", "s56"],
            "s 619 ff (service contract: NOT READ)": ["s619"],
            "art 6(1)(a),(b),(f)": ["art6"],
            "Article 226": ["art226"],
            "art226": ["art226"],
            "recital 47": ["rec47"],
            "annex I": ["annex-i"],
            "nonsense": [],
        }
        for text, expected in cases.items():
            self.assertEqual(lc.parse_provisions(text), expected, text)

    def test_table_of_contents_does_not_start_articles(self) -> None:
        text, _, _ = lc.extract_text(fixture("eu_act.xhtml"), "application/xhtml+xml")
        sections = {s["anchor"]: s for s in lc.split_sections(text)}
        self.assertEqual(list(sections), ["rec1", "rec2", "art1", "art2a", "annex-i"])
        self.assertIn("Subject matter and objectives", sections["art1"]["heading"])
        self.assertTrue(str(sections["rec1"]["heading"]).startswith("(1) The protection"))

    def test_language_detection(self) -> None:
        for name, lang in (("rt_act_v1.html", "et"), ("eu_act.xhtml", "en"), ("eu_act_lt.xhtml", "lt")):
            text, _, _ = lc.extract_text(fixture(name), "text/html")
            self.assertEqual(lc.detect_language(text), lang, name)

    def test_celex_consolidation_date(self) -> None:
        self.assertEqual(lc.version_from_celex("http://x/celex/02006L0112-20250101"), "2025-01-01")
        self.assertIsNone(lc.version_from_celex("http://x/celex/32006L0112"))


def minimal_pdf(text: str) -> bytes:
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


class PdfTests(unittest.TestCase):
    @unittest.skipUnless(lc.find_pdftotext(), "pdftotext not installed")
    def test_pdf_text_is_extracted(self) -> None:
        text, _, status = lc.extract_text(minimal_pdf("Article 13 Unsolicited communications"), "application/pdf")
        self.assertEqual(status, "ok (pdftotext -layout)")
        self.assertIn("Article 13 Unsolicited communications", text or "")

    def test_pdf_without_tool_is_marked_pending(self) -> None:
        with mock.patch.object(lc, "find_pdftotext", return_value=None):
            text, _, status = lc.extract_text(minimal_pdf("x"), "application/pdf")
        self.assertIsNone(text)
        self.assertTrue(status.startswith("pending: pdftotext not found"))


class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        if self.path == "/ok":
            if self.headers.get("If-None-Match") == '"v1"':
                self.send_response(304)
                self.end_headers()
                return
            body = f"UA={self.headers.get('User-Agent')}".encode()
            self.send_response(200)
            self.send_header("ETag", '"v1"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/short":
            self.send_response(200)
            self.send_header("Content-Length", "1000")
            self.end_headers()
            self.wfile.write(b"x" * 18)
            self.wfile.flush()
            self.close_connection = True
        elif self.path == "/slow":
            time.sleep(1.5)
            self.send_response(200)
            self.end_headers()
        else:
            self.send_response(500)
            self.end_headers()

    def log_message(self, *args: object) -> None:
        pass


class HttpGetTests(unittest.TestCase):
    """Exercises the real urllib path against a loopback server."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_ok_sends_user_agent_and_returns_etag(self) -> None:
        resp = lc.http_get(f"{self.base}/ok", {})
        self.assertEqual(resp.status, 200)
        self.assertEqual(resp.body, b"UA=bt-labs-law-cache/1.0")
        self.assertEqual(resp.headers["etag"], '"v1"')

    def test_not_modified(self) -> None:
        self.assertEqual(lc.http_get(f"{self.base}/ok", {"If-None-Match": '"v1"'}).status, 304)

    def test_http_error_is_readable(self) -> None:
        with self.assertRaisesRegex(lc.FetchError, "HTTP 500"):
            lc.http_get(f"{self.base}/fail", {})

    def test_incomplete_body_is_an_error(self) -> None:
        with self.assertRaisesRegex(lc.FetchError, "incomplete response"):
            lc.http_get(f"{self.base}/short", {})

    def test_non_http_scheme_is_refused(self) -> None:
        with self.assertRaisesRegex(lc.FetchError, "only http and https"):
            lc.http_get("file:///etc/passwd", {})

    def test_timeout(self) -> None:
        with self.assertRaisesRegex(lc.FetchError, "timed out"):
            lc.http_get(f"{self.base}/slow", {}, timeout=0.3)


if __name__ == "__main__":
    unittest.main()
