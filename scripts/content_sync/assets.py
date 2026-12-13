"""HTML asset patching for content migration (path-independent)."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

EMBED_SCRIPT_OLD = re.compile(
    r'<script\s+src="[^"]*qm-embed-child\.js"\s*defer\s*></script>',
    re.IGNORECASE,
)
EMBED_SCRIPT_NEW = '<script src="/embed/qm-embed-child.js" defer></script>'


def patch_html_embed_script(text: str) -> str:
    text = re.sub(
        r'src="(?:\.\./)+04-Shared-Resources/embed/qm-embed-child\.js"',
        'src="/embed/qm-embed-child.js"',
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r'src="(?:\.\./)+embed/qm-embed-child\.js"',
        'src="/embed/qm-embed-child.js"',
        text,
        flags=re.IGNORECASE,
    )
    text = EMBED_SCRIPT_OLD.sub(EMBED_SCRIPT_NEW, text)
    if "/embed/qm-embed-child.js" not in text and "qm-embed-child.js" not in text:
        if "</body>" in text:
            text = text.replace("</body>", f"{EMBED_SCRIPT_NEW}\n</body>")
    return text


def prepare_html_content(text: str) -> str:
    """Patch HTML for production embed helpers (idempotent)."""
    return patch_html_embed_script(text)


def copy_and_patch_html(src: Path, dest: Path) -> None:
    text = src.read_text(encoding="utf-8")
    text = prepare_html_content(text)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # LF on disk so hashes match prepared_html_bytes (avoids Windows CRLF expansion).
    dest.write_text(text, encoding="utf-8", newline="\n")


def prepared_html_bytes(src: Path) -> bytes:
    text = prepare_html_content(src.read_text(encoding="utf-8"))
    return text.encode("utf-8")


def semantic_prepared_html_sha256(path: Path) -> str:
    """Hash of embed-prepared HTML; idempotent on already-published files."""
    text = prepare_html_content(path.read_text(encoding="utf-8"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()