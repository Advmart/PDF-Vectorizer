"""Smoke test for the Flask web service defined in app.py.

Runs entirely in-process thanks to Flask's test client, so no server, no
network and no live deployment are required. Requires Flask (and a reachable
Ghostscript binary - the bundled third_party one is used on Windows).

Usage:
    pip install flask
    python scripts/smoke_web.py

Checks performed
----------------
1. GET  /            landing page renders
2. GET  /healthz     Ghostscript + temp dir are usable
3. POST /outline     valid PDF (browser-style Accept header) -> PDF download
4. POST /outline     same as an API client (no Accept: text/html)
5. POST /outline     no file        -> 400, friendly error
6. POST /outline     non-.pdf name  -> 400, friendly error
7. POST /outline     empty file     -> 400, friendly error
8. POST /outline     Ghostscript missing -> 500 error PAGE + /healthz hint
                     (reproduces the Railway "gs not found" failure mode)
9. GET  /healthz     still healthy after the simulation is undone
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from make_test_pdf import build_minimal_pdf  # noqa: E402

from app import app  # noqa: E402

client = app.test_client()
RULE = "=" * 70
PDF_BYTES = build_minimal_pdf()


def post_pdf(payload: bytes, filename: str = "test.pdf", html: bool = False):
    headers = {"Accept": "text/html,application/xhtml+xml"} if html else {}
    return client.post(
        "/outline",
        data={"file": (io.BytesIO(payload), filename)},
        content_type="multipart/form-data",
        headers=headers,
    )


def main() -> int:
    print(RULE)
    print("1) GET /")
    resp = client.get("/")
    print("   status:", resp.status_code, "| content-type:", resp.content_type)
    assert resp.status_code == 200, "landing page must render"
    assert b"Try CurvePDF Online" in resp.data, "upload form missing"

    print(RULE)
    print("2) GET /healthz")
    resp = client.get("/healthz")
    health = resp.get_json()
    print("   status:", resp.status_code)
    print(json.dumps(health, indent=2))
    assert resp.status_code == 200
    assert health["status"] == "ok", "Ghostscript must be usable for this smoke test"

    print(RULE)
    print("3) POST /outline (valid PDF, browser Accept header)")
    resp = post_pdf(PDF_BYTES, html=True)
    print("   status:", resp.status_code, "| content-type:", resp.content_type)
    print("   content-disposition:", resp.headers.get("Content-Disposition"))
    print("   size:", len(resp.data), "bytes")
    assert resp.status_code == 200, resp.data[:800]
    assert resp.data[:4] == b"%PDF", "response must be a PDF"
    assert "test_curves.pdf" in (resp.headers.get("Content-Disposition") or "")

    print(RULE)
    print("4) POST /outline (API client, no Accept: text/html)")
    resp = post_pdf(PDF_BYTES)
    print("   status:", resp.status_code, "| content-type:", resp.content_type)
    assert resp.status_code == 200

    print(RULE)
    print("5) POST /outline (no file) -> friendly error, not a traceback")
    resp = client.post("/outline", data={}, content_type="multipart/form-data")
    print("   status:", resp.status_code, "| body:", resp.get_json())
    assert resp.status_code == 400

    print(RULE)
    print("6) POST /outline (non-PDF extension)")
    resp = post_pdf(b"not a pdf", filename="notes.txt")
    print("   status:", resp.status_code, "| body:", resp.get_json())
    assert resp.status_code == 400

    print(RULE)
    print("7) POST /outline (empty file)")
    resp = post_pdf(b"", filename="empty.pdf")
    print("   status:", resp.status_code, "| body:", resp.get_json())
    assert resp.status_code == 400

    print(RULE)
    print("8) POST /outline with Ghostscript MISSING (the Railway failure mode)")
    import src.infrastructure.ghostscript.commands as gs_commands

    original_finder = gs_commands.find_ghostscript
    gs_commands.find_ghostscript = lambda: None  # force the 'gs' fallback
    try:
        resp = post_pdf(PDF_BYTES, html=True)
        print("   status:", resp.status_code, "| content-type:", resp.content_type)
        assert resp.status_code == 500
        assert b"Could not convert your PDF" in resp.data, "error.html not rendered"
        assert b"/healthz" in resp.data, "error page should point at /healthz"
        print("   -> rendered templates/error.html with a /healthz hint")

        resp = post_pdf(PDF_BYTES)
        print("   API response:", resp.status_code, resp.get_json())
        assert resp.status_code == 500
        assert "not found" in resp.get_json()["error"].lower()
        assert "/healthz" in resp.get_json()["detail"]
    finally:
        gs_commands.find_ghostscript = original_finder

    print(RULE)
    print("9) GET /healthz after restoring Ghostscript")
    resp = client.get("/healthz")
    print("   status:", resp.get_json()["status"])
    assert resp.get_json()["status"] == "ok"

    print(RULE)
    print("ALL SMOKE TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
