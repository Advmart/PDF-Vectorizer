# CurvePDF web service image (Railway)
#
# Railway prefers a Dockerfile over its auto-detected builders, so the runtime
# image is fully deterministic:
#   * Ghostscript (provides the `gs` binary) is installed via apt-get
#   * gunicorn timeout is larger than GhostscriptAdapter's subprocess timeout
#
# Root cause of the former "Ghostscript (gs) not found" error was that Railway
# builds this repo with Railpack, which ignores nixpacks.toml entirely - so the
# `aptPkgs = ["ghostscript"]` line was never executed. This Dockerfile removes
# that ambiguity.

FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive \
    TMPDIR=/tmp \
    PORT=8080

# ---------------------------------------------------------------------------
# System dependency: Ghostscript
# `-dNoOutputFonts` (used by build_outline_command) requires Ghostscript >= 9.56.
# Debian bookworm ships 10.x, which is fine.
# ---------------------------------------------------------------------------
RUN apt-get update \
    && apt-get install -y --no-install-recommends ghostscript \
    && rm -rf /var/lib/apt/lists/* \
    && gs --version

WORKDIR /app

# ---------------------------------------------------------------------------
# Python dependencies (separate layer for better build caching)
# ---------------------------------------------------------------------------
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

# gunicorn timeout (300s) must stay ABOVE the Ghostscript subprocess timeout
# (240s, see src/infrastructure/ghostscript/adapter.py) so that a slow but
# legitimate conversion is never killed by the worker watchdog.
# --threads lets several conversions run inside the single worker process.
CMD ["sh", "-c", "exec gunicorn app:app \
  --bind 0.0.0.0:${PORT:-8080} \
  --workers 1 \
  --threads 4 \
  --timeout 300 \
  --graceful-timeout 30 \
  --access-logfile - \
  --error-logfile -"]
