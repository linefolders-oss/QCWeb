"""Source path helpers for migration scripts (Linefolders via content_sync)."""

from __future__ import annotations

from pathlib import Path

from content_sync.config import ContentArea, ContentSourceConfig, get_source_config
from content_sync.source_resolver import resolve_chapter, resolve_module

_SOURCE_ROOT_ARG: Path | str | None = None


def set_migration_source_root(explicit: Path | str | None) -> None:
    global _SOURCE_ROOT_ARG
    _SOURCE_ROOT_ARG = explicit


def migration_config() -> ContentSourceConfig:
    return get_source_config(_SOURCE_ROOT_ARG)


def class_notes_root(config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    return cfg.area_path(ContentArea.CLASS_NOTES).absolute


def essence_root(config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    return cfg.area_path(ContentArea.ESSENCE_LINEAR_ALGEBRA).absolute


def basic_maths_root(config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    return cfg.area_path(ContentArea.BASIC_MATHEMATICS).absolute


def supplementary_root(config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    return cfg.area_path(ContentArea.SUPPLEMENTARY_NOTES).absolute


def shared_embed_root(config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    return cfg.area_path(ContentArea.SHARED_EMBED).absolute


def module_dir(module_number: int, config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    res = resolve_module(module_number, cfg)
    if res.ambiguous:
        raise ValueError(f"Ambiguous module directories for module {module_number}")
    if not res.directory:
        raise FileNotFoundError(f"No module directory for module {module_number}")
    return res.directory


def chapter_dir(chapter_number: int, config: ContentSourceConfig | None = None) -> Path:
    cfg = config or migration_config()
    res = resolve_chapter(chapter_number, cfg)
    if res.ambiguous:
        raise ValueError(f"Ambiguous chapter directories for chapter {chapter_number}")
    if not res.directory:
        raise FileNotFoundError(f"No chapter directory for chapter {chapter_number}")
    return res.directory


def resolve_notes_file(*candidates: str | Path, base: Path) -> Path | None:
    for rel in candidates:
        p = base / rel
        if p.is_file():
            return p
    return None


DEFAULT_NOTE_CANDIDATES = (
    "notes/lecture-notes.md",
    "notes/notes.md",
    "lecture-notes.md",
    "notes.md",
    "Lecture_Notes.md",
)