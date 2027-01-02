"""CurvePDF web service (Flask).

Routes
------
GET  /          Landing page with the upload form.
POST /outline   Convert every font in the uploaded PDF to vector curves.
GET  /healthz   Runtime diagnostics: is Ghostscript reachable, which version,
                is the temp directory writable. Use this to verify a deployment
                without uploading a file.

Access control
--------------
The service is meant for a small internal team, so every route can be gated
behind HTTP Basic Auth by setting ``CURVEPDF_USER`` and ``CURVEPDF_PASSWORD``
in the environment (never in the repository). When either variable is missing
the service stays open, so local runs and the smoke scripts keep working.

Why /healthz exists
-------------------
The service used to fail with ``Ghostscript (gs) not found`` because Railway
builds with Railpack, which ignores ``nixpacks.toml``. The fix lives in
``Dockerfile`` (apt-get install ghostscript) and ``railpack.json``; /healthz
makes the result of that fix directly observable from the browser.
"""

from __future__ import annotations

import hmac
import io
import logging
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from flask import Flask, Response, jsonify, render_template, request, send_file

from src.application.dto.outline_request import OutlineRequest
from src.application.use_cases.outline_pdf import OutlinePDFUseCase
from src.domain.services.outline_service import OutlineService
from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
from src.infrastructure.ghostscript.commands import find_ghostscript
from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository


# 64 MB is plenty for a print-ready PDF and protects the container from OOM.
MAX_UPLOAD_BYTES = 64 * 1024 * 1024
# `gs --version` should answer instantly; never let a hung binary block a request.
GS_VERSION_TIMEOUT = 10

# --------------------------------------------------------------------------- #
# Internal access control (HTTP Basic Auth)
# --------------------------------------------------------------------------- #
# Keeping the credentials in the environment (Railway variables) means the
# internal URL and password are never committed to git.
#   * neither variable set  -> open (local dev, smoke scripts unchanged)
#   * both set              -> every route requires Basic Auth
#   * only one of them set  -> fail CLOSED (503) so a typo can never leave the
#                              deployment silently unprotected
AUTH_USER = os.environ.get("CURVEPDF_USER", "")
AUTH_PASSWORD = os.environ.get("CURVEPDF_PASSWORD", "")
AUTH_CONFIGURED = bool(AUTH_USER or AUTH_PASSWORD)
AUTH_ENABLED = bool(AUTH_USER and AUTH_PASSWORD)
AUTH_MISCONFIGURED = AUTH_CONFIGURED and not AUTH_ENABLED
AUTH_REALM = "CurvePDF"

# --------------------------------------------------------------------------- #
# Optional footer attribution
# --------------------------------------------------------------------------- #
# This repository is public, so the company name is injected from the deploy
# environment instead of being committed. Set it in Railway as:
#   CURVEPDF_COMPANY=<your company legal name>
# The footer line is rendered only when the variable is non-empty.
COMPANY = os.environ.get("CURVEPDF_COMPANY", "").strip()


def _configure_logging() -> None:
    """Send structured-ish logs to stdout so Railway shows them in Deploy logs."""
    level_name = os.environ.get("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s [%(name)s] %(message)s",
        stream=sys.stdout,
        force=True,
    )


_configure_logging()
logger = logging.getLogger("curvepdf.web")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES


def _constant_time_equals(left: str, right: str) -> bool:
    """Compare two secrets without leaking length/prefix through timing.

    ``hmac.compare_digest`` only accepts ASCII ``str``; encoding to UTF-8 bytes
    first keeps non-ASCII passwords from raising ``TypeError``.
    """
    return hmac.compare_digest(left.encode("utf-8"), right.encode("utf-8"))


@app.before_request
def _require_basic_auth():
    """Gate every route behind HTTP Basic Auth when credentials are configured.

    Returning 401 with ``WWW-Authenticate`` makes browsers show their native
    login dialog; curl/API clients can send the same header. ``/healthz`` is
    protected as well because it leaks filesystem paths and platform details.
    """
    if AUTH_MISCONFIGURED:
        logger.error("auth: fail-closed, CURVEPDF_USER/CURVEPDF_PASSWORD is half-set")
        return Response(
            "Server misconfigured: set BOTH CURVEPDF_USER and CURVEPDF_PASSWORD.\n",
            503,
            mimetype="text/plain",
        )

    if not AUTH_ENABLED:
        return None

    auth = request.authorization
    if (
        auth is not None
        and (auth.type or "").lower() == "basic"
        and _constant_time_equals(auth.username or "", AUTH_USER)
        and _constant_time_equals(auth.password or "", AUTH_PASSWORD)
    ):
        return None

    logger.warning(
        "auth: rejected %s %s from %s",
        request.method,
        request.path,
        request.remote_addr,
    )
    return Response(
        "Authentication required to use this CurvePDF deployment.\n",
        401,
        {"WWW-Authenticate": f'Basic realm="{AUTH_REALM}", charset="UTF-8"'},
        mimetype="text/plain",
    )


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _ghostscript_info() -> dict:
    """Probe for the Ghostscript binary and its version.

    Returns a dict with ``gs_path``, ``gs_available``, ``gs_version`` and
    ``gs_error`` so callers can report *why* Ghostscript is unusable.
    """
    info: dict = {
        "gs_path": None,
        "gs_available": False,
        "gs_version": None,
        "gs_error": None,
    }

    gs_path = find_ghostscript()
    if not gs_path:
        info["gs_error"] = (
            "No Ghostscript binary found. Checked the bundled third_party "
            "directory and PATH. Install it with: apt-get install ghostscript"
        )
        return info

    info["gs_path"] = str(gs_path)
    try:
        proc = subprocess.run(
            [str(gs_path), "--version"],
            capture_output=True,
            text=True,
            timeout=GS_VERSION_TIMEOUT,
        )
    except Exception as exc:  # noqa: BLE001 - reported back to the caller
        info["gs_error"] = f"{type(exc).__name__}: {exc}"
        return info

    if proc.returncode == 0:
        info["gs_available"] = True
        info["gs_version"] = (proc.stdout or "").strip() or None
    else:
        detail = (proc.stderr or proc.stdout or "").strip()
        info["gs_error"] = f"`gs --version` exited with {proc.returncode}: {detail[:500]}"

    return info


def _tmp_dir_writable() -> tuple[bool, Optional[str]]:
    """Verify the process can actually create/delete files in the temp dir."""
    try:
        fd, probe = tempfile.mkstemp(prefix="curvepdf-healthz-", suffix=".tmp")
        os.close(fd)
        os.unlink(probe)
        return True, None
    except Exception as exc:  # noqa: BLE001 - reported back to the caller
        return False, f"{type(exc).__name__}: {exc}"


def _build_use_case() -> OutlinePDFUseCase:
    """Wire the hexagonal layers together (infrastructure -> domain -> app)."""
    adapter = GhostscriptAdapter()
    service = OutlineService(pdf_processor=adapter)
    repository = InMemoryJobRepository()
    return OutlinePDFUseCase(service, repository)


def _wants_html() -> bool:
    """True when the caller is a browser form submission, not an API client."""
    return "text/html" in (request.headers.get("Accept") or "")


def _error_response(message: str, status: int, detail: Optional[str] = None):
    """Render an error either as an HTML page (browser) or as JSON (API)."""
    if _wants_html():
        return (
            render_template(
                "error.html",
                message=message,
                status=status,
                detail=detail,
            ),
            status,
        )
    payload = {"error": message}
    if detail:
        payload["detail"] = detail
    return jsonify(payload), status


def _download_name(original_filename: str) -> str:
    """Derive a safe `*_curves.pdf` download name from the uploaded filename."""
    stem = Path(original_filename).stem or "document"
    safe_stem = "".join(ch for ch in stem if ch.isalnum() or ch in " .-_()").strip()
    return f"{safe_stem or 'document'}_curves.pdf"


def _current_year() -> int:
    """Current year for the footer copyright notice.

    Computed per request (not at import time) so a long-running container rolls
    over correctly on Jan 1 without a redeploy. This UTC value is the no-JS
    fallback; the template also refreshes it in the browser so a visitor in
    UTC+8 sees the new year immediately.
    """
    return datetime.now(timezone.utc).year


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #
@app.route("/")
def index():
    return render_template("index.html", company=COMPANY, year=_current_year())


@app.route("/healthz")
def healthz():
    """Deployment diagnostics - no file upload required.

    Returns HTTP 200 with ``status: "ok"`` when Ghostscript and the temp
    directory are both usable, otherwise ``status: "degraded"`` (still 200 so a
    misconfigured deploy does not enter a restart loop; read the body instead).
    """
    gs = _ghostscript_info()
    tmp_ok, tmp_error = _tmp_dir_writable()
    healthy = bool(gs["gs_available"]) and tmp_ok

    payload = {
        "status": "ok" if healthy else "degraded",
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "ghostscript": gs,
        "tmp_writable": tmp_ok,
        "tmp_error": tmp_error,
        "max_upload_mb": MAX_UPLOAD_BYTES // (1024 * 1024),
        "auth_enabled": AUTH_ENABLED,
        "builder": os.environ.get("RAILPACK_BUILD_CMD")
        or ("nixpacks" if os.environ.get("NIXPACKS_PATH") else None),
    }

    if healthy:
        logger.info("healthz: ok (gs %s at %s)", gs["gs_version"], gs["gs_path"])
    else:
        logger.error("healthz: degraded - %s", payload)

    return jsonify(payload), 200


@app.route("/outline", methods=["POST"])
def outline():
    """Convert the uploaded PDF's fonts to vector curves and return the result."""
    upload = request.files.get("file")
    if upload is None or not upload.filename:
        return _error_response("No file was uploaded. Please choose a PDF file.", 400)

    if not upload.filename.lower().endswith(".pdf"):
        return _error_response(
            f"'{upload.filename}' is not a PDF. Only .pdf files are supported.", 400
        )

    # Per-request working directory: concurrent uploads can no longer overwrite
    # each other's /tmp/input.pdf (the previous implementation used fixed paths).
    workdir = Path(tempfile.mkdtemp(prefix="curvepdf-"))
    input_path = workdir / "input.pdf"
    output_path = workdir / "output.pdf"

    try:
        upload.save(input_path)
        size = input_path.stat().st_size
        logger.info(
            "outline: received '%s' (%d bytes) -> %s", upload.filename, size, workdir
        )

        if size == 0:
            return _error_response(
                "The uploaded file is empty (0 bytes). Please re-export the PDF.", 400
            )

        response = _build_use_case().execute(
            OutlineRequest(input_path=input_path, output_path=output_path)
        )

        if not response.success:
            message = response.error_message or "Conversion failed."
            logger.error("outline: job %s failed: %s", response.job_id, message)
            # A missing Ghostscript binary is an infrastructure fault, not a user
            # error - point the operator at /healthz instead of blaming the file.
            hint = None
            if "not found" in message.lower():
                hint = (
                    "Ghostscript is unavailable in this container. "
                    "Open /healthz for details (see Dockerfile)."
                )
            return _error_response(message, 500, detail=hint)

        if not output_path.exists() or output_path.stat().st_size == 0:
            logger.error(
                "outline: job %s reported success but produced no output", response.job_id
            )
            return _error_response("Conversion produced no output file.", 500)

        logger.info(
            "outline: job %s succeeded (%d bytes)", response.job_id, output_path.stat().st_size
        )

        # Read into memory so the finally-block can safely delete the workdir.
        data = io.BytesIO(output_path.read_bytes())
        return send_file(
            data,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=_download_name(upload.filename),
        )

    except Exception:  # noqa: BLE001 - last-resort guard, always logged
        logger.exception("outline: unexpected error while processing '%s'", upload.filename)
        return _error_response(
            "Unexpected server error while converting the PDF.",
            500,
            detail=traceback.format_exc() if os.environ.get("CURVEPDF_DEBUG") else None,
        )
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


@app.errorhandler(413)
def payload_too_large(_error):
    limit_mb = MAX_UPLOAD_BYTES // (1024 * 1024)
    return _error_response(
        f"The file is too large. The maximum upload size is {limit_mb} MB.", 413
    )


@app.errorhandler(500)
def internal_error(_error):
    logger.exception("unhandled 500")
    return _error_response("Unexpected server error.", 500)


# --------------------------------------------------------------------------- #
# Startup diagnostics - printed once to the Railway Deploy logs
# --------------------------------------------------------------------------- #
_startup_gs = _ghostscript_info()
if _startup_gs["gs_available"]:
    logger.info(
        "Ghostscript ready: %s (version %s)", _startup_gs["gs_path"], _startup_gs["gs_version"]
    )
else:
    logger.error("Ghostscript NOT available: %s", _startup_gs["gs_error"])

if AUTH_ENABLED:
    logger.info("HTTP Basic Auth ENABLED for user '%s'", AUTH_USER)
elif AUTH_MISCONFIGURED:
    logger.error(
        "HTTP Basic Auth MISCONFIGURED: set BOTH CURVEPDF_USER and "
        "CURVEPDF_PASSWORD - every request now fails closed with 503"
    )
else:
    logger.warning(
        "HTTP Basic Auth DISABLED - anyone with the URL can convert PDFs. "
        "Set CURVEPDF_USER and CURVEPDF_PASSWORD to protect this deployment."
    )

logger.info(
    "Footer attribution (CURVEPDF_COMPANY): %s",
    COMPANY or "(not set - no extra footer line rendered)",
)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
