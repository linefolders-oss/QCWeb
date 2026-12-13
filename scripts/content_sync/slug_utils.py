"""
Deterministic slug generation for newly discovered content (existing slugs are never changed).
"""

from __future__ import annotations

import re
import unicodedata

_RESERVED = frozenset(
    {
        "index",
        "con",
        "prn",
        "aux",
        "nul",
        "com1",
        "lpt1",
    }
)

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify_segment(text: str, *, max_length: int = 80) -> str:
    """ASCII kebab-case slug segment from a human title."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"^\d{1,2}[-_.\s]+", "", text)
    text = _SLUG_RE.sub("-", text).strip("-")
    text = re.sub(r"-{2,}", "-", text)
    if not text:
        text = "untitled"
    if text in _RESERVED:
        text = f"{text}-lesson"
    return text[:max_length].rstrip("-")


def module_slug(module_number: int, module_folder_name: str) -> str:
    title = re.sub(r"^\d+\s*", "", module_folder_name).strip()
    seg = slugify_segment(title)
    return f"module-{module_number:02d}-{seg}"


def essence_chapter_slug(chapter_number: int, chapter_folder_name: str) -> str:
    title = re.sub(r"^\d{1,2}-", "", chapter_folder_name).strip()
    seg = slugify_segment(title)
    return f"{chapter_number:02d}-{seg}"


def lesson_slug_from_name(name: str) -> str:
    base = name
    if base.lower().endswith(".md"):
        base = base[:-3]
    base = re.sub(r"^\d{1,2}[-_.\s]+", "", base)
    base = base.replace("_", " ")
    return slugify_segment(base)


def collision_keys(slug: str, destination_mdx: str) -> set[str]:
    """Keys for collision detection (case-insensitive on Windows)."""
    keys = {slug.lower(), destination_mdx.lower()}
    keys.add(destination_mdx.replace("/", "\\").lower())
    return keys