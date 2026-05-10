"""Extract plain text from uploaded files — entirely in memory.

Original file bytes are NEVER written to disk. The caller hands us bytes,
we hand back a (text, optional_front_matter_dict) tuple. Whatever the
caller does with the bytes after that (typically, garbage-collect them)
is up to them.

Supported formats:
    .md  / .txt   — UTF-8 text (with optional YAML-style front matter)
    .pdf          — pypdf text extraction (one page per "block", joined)
    .docx         — python-docx paragraph extraction
"""
from __future__ import annotations

import io
import re
from typing import Dict, Tuple

FRONT_MATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)


def parse_front_matter(text: str) -> Tuple[Dict[str, str], str]:
    """Tiny YAML-like front matter parser. Returns (meta, body).

    Supports only `key: value` lines. Anything fancier is ignored. Used
    for the seed corpus under data/, where authors hand-write front matter.
    """
    m = FRONT_MATTER_RE.match(text)
    if not m:
        return {}, text
    front, body = m.group(1), m.group(2)
    meta: Dict[str, str] = {}
    for line in front.splitlines():
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


def _extract_pdf(data: bytes) -> str:
    from pypdf import PdfReader  # local import — only needed if a PDF arrives

    reader = PdfReader(io.BytesIO(data))
    pages = []
    for p in reader.pages:
        try:
            pages.append(p.extract_text() or "")
        except Exception:  # noqa: BLE001
            pages.append("")
    return "\n\n".join(t.strip() for t in pages if t.strip())


def _extract_docx(data: bytes) -> str:
    from docx import Document  # local import — python-docx

    doc = Document(io.BytesIO(data))
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    # Also pull in table cells, which docx authors often use for structured info.
    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                paras.append(" | ".join(cells))
    return "\n".join(paras)


def extract_text(filename: str, data: bytes) -> Tuple[str, Dict[str, str]]:
    """Dispatch by file extension. Returns (text, parsed_front_matter_meta).

    `parsed_front_matter_meta` is non-empty only for .md/.txt files that
    happened to contain a leading `---` block.
    """
    name = filename.lower()
    if name.endswith(".md") or name.endswith(".markdown") or name.endswith(".txt"):
        text = data.decode("utf-8", errors="replace")
        meta, body = parse_front_matter(text)
        return body, meta
    if name.endswith(".pdf"):
        return _extract_pdf(data), {}
    if name.endswith(".docx"):
        return _extract_docx(data), {}
    raise ValueError(
        f"Unsupported file type: {filename}. "
        "Supported: .md, .txt, .pdf, .docx"
    )


SUPPORTED_EXTENSIONS = ["md", "markdown", "txt", "pdf", "docx"]
