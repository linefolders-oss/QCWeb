"""Version fingerprints for converter and mapping configuration."""

from __future__ import annotations

import hashlib
from pathlib import Path

_PACKAGE = Path(__file__).resolve().parent
_CONVERTER_MODULES = (
    "markdown_converter.py",
    "qm_converter.py",
    "unicode_math_normalization.py",
    "assets.py",
    "migration_preview.py",
)


def mapping_fingerprint(map_path: Path | None = None) -> str:
    p = map_path or _PACKAGE / "existing_content_map.json"
    return hashlib.sha256(p.read_bytes()).hexdigest()


def converter_fingerprint() -> str:
    h = hashlib.sha256()
    for name in sorted(_CONVERTER_MODULES):
        h.update(name.encode())
        h.update((_PACKAGE / name).read_bytes())
    return h.hexdigest()