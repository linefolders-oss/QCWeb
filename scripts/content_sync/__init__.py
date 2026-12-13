"""
Shared configuration and path resolution for Linefolders → website content sync.

Importing this package does not require the external source directory to exist.
"""

from __future__ import annotations

from content_sync.config import (
    DEFAULT_SOURCE_ROOT,
    ENV_SOURCE_ROOT,
    ContentArea,
    ContentSourceConfig,
    SourceRootConfig,
    area_relative_path,
    get_source_config,
)
from content_sync.source_resolver import (
    ChapterResolution,
    ChapterScan,
    LessonMarkdownScan,
    MarkdownRole,
    ModuleResolution,
    ModuleScan,
    classify_markdown,
    resolve_chapter,
    resolve_module,
    scan_chapters,
    scan_lesson_markdown,
    scan_modules,
)

__all__ = [
    "DEFAULT_SOURCE_ROOT",
    "ENV_SOURCE_ROOT",
    "ContentArea",
    "ContentSourceConfig",
    "SourceRootConfig",
    "area_relative_path",
    "get_source_config",
    "ChapterResolution",
    "ChapterScan",
    "LessonMarkdownScan",
    "MarkdownRole",
    "ModuleResolution",
    "ModuleScan",
    "classify_markdown",
    "resolve_chapter",
    "resolve_module",
    "scan_chapters",
    "scan_lesson_markdown",
    "scan_modules",
]