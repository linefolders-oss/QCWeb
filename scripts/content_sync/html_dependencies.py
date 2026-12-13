"""Static extraction of local asset references from HTML, CSS, and JS."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

SCRIPT_SRC_RE = re.compile(
    r"<script[^>]+src=[\"']([^\"'#?]+)",
    re.IGNORECASE,
)
LINK_HREF_RE = re.compile(
    r"<link[^>]+href=[\"']([^\"'#?]+)",
    re.IGNORECASE,
)
IMG_SRC_RE = re.compile(
    r"<img[^>]+src=[\"']([^\"'#?]+)",
    re.IGNORECASE,
)
IFRAME_SRC_RE = re.compile(
    r"<iframe[^>]+src=[\"']([^\"'#?]+)",
    re.IGNORECASE,
)
CSS_URL_RE = re.compile(r"""url\(\s*['"]?([^'")\s]+)['"]?\s*\)""", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(
    r"""@import\s+['"]([^'"]+)['"]""",
    re.IGNORECASE,
)
JS_IMPORT_RE = re.compile(
    r"""(?:import\s+[^'"]+from\s+|import\s*)['"]([^'"]+)['"]""",
)


def _strip_query_fragment(url: str) -> str:
    return url.split("#", 1)[0].split("?", 1)[0]


def is_external_reference(url: str) -> bool:
    u = url.strip()
    if not u:
        return True
    lower = u.lower()
    if lower.startswith(("http://", "https://", "//", "data:", "mailto:", "javascript:")):
        return True
    if u.startswith("/"):
        return True
    return False


def resolve_local_reference(base_file: Path, reference: str) -> Path | None:
    ref = unquote(_strip_query_fragment(reference.strip()))
    if is_external_reference(ref):
        return None
    try:
        target = (base_file.parent / ref).resolve()
    except (OSError, ValueError):
        return None
    return target


def extract_html_references(text: str) -> list[str]:
    refs: list[str] = []
    for pat in (SCRIPT_SRC_RE, LINK_HREF_RE, IMG_SRC_RE, IFRAME_SRC_RE):
        refs.extend(pat.findall(text))
    return refs


def extract_css_references(text: str) -> list[str]:
    refs: list[str] = []
    refs.extend(CSS_URL_RE.findall(text))
    refs.extend(CSS_IMPORT_RE.findall(text))
    return refs


def extract_js_imports(text: str) -> list[str]:
    return JS_IMPORT_RE.findall(text)


def collect_local_dependencies(
    file_path: Path,
    *,
    text: str | None = None,
    seen: set[Path] | None = None,
) -> tuple[list[Path], list[str]]:
    """
    Return resolved local dependency paths and warnings for unresolvable refs.
    Does not execute code; dynamic imports are reported via warnings only.
    """
    seen = seen or set()
    if file_path in seen:
        return [], []
    seen.add(file_path)

    if text is None:
        if not file_path.is_file():
            return [], [f"Missing file for dependency scan: {file_path}"]
        text = file_path.read_text(encoding="utf-8", errors="replace")

    refs: list[str] = []
    suffix = file_path.suffix.lower()
    if suffix in (".html", ".htm"):
        refs.extend(extract_html_references(text))
    elif suffix == ".css":
        refs.extend(extract_css_references(text))
    elif suffix in (".js", ".mjs"):
        refs.extend(extract_js_imports(text))
        if "${" in text or "import(" in text:
            return [], ["dynamic_import_not_resolved"]

    deps: list[Path] = []
    warnings: list[str] = []
    for ref in refs:
        if is_external_reference(ref):
            continue
        resolved = resolve_local_reference(file_path, ref)
        if resolved is None:
            warnings.append(f"unresolved_reference:{ref}")
            continue
        if not resolved.is_file():
            warnings.append(f"missing_dependency:{ref}")
            continue
        deps.append(resolved)
        sub_deps, sub_warn = collect_local_dependencies(resolved, seen=seen)
        deps.extend(sub_deps)
        warnings.extend(sub_warn)
    return deps, warnings