"""Generate a minimal, valid single-page PDF with text (no external dependencies).

Used by ``scripts/smoke_web.py`` to verify the /outline endpoint end-to-end
without needing a real-world PDF fixture.

Usage:
    python scripts/make_test_pdf.py sample.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List


def build_minimal_pdf(text: bytes = b"Hello CurvePDF") -> bytes:
    """Return the bytes of a valid 1-page PDF containing `text` in Helvetica."""
    objects: List[bytes] = []

    def add(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    font_id = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    contents = b"BT /F1 24 Tf 20 100 Td (" + text + b") Tj ET"
    content_id = add(
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(contents), contents)
    )
    page_id = add(
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 200] "
        b"/Resources << /Font << /F1 %d 0 R >> >> /Contents %d 0 R >>"
        % (font_id, content_id)
    )
    pages_id = add(b"<< /Type /Pages /Kids [%d 0 R] /Count 1 >>" % page_id)
    catalog_id = add(b"<< /Type /Catalog /Pages %d 0 R >>" % pages_id)

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (index, body)

    xref_pos = len(out)
    out += b"xref\n0 %d\n" % (len(objects) + 1)
    out += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1,
        catalog_id,
        xref_pos,
    )

    return bytes(out)


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "sample.pdf")
    payload = build_minimal_pdf()
    target.write_bytes(payload)
    print(f"wrote {target} ({len(payload)} bytes)")
