"""
Structured discovery manifest types and JSON serialization.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ModulePublicationStatus(str, Enum):
    PUBLISHABLE = "publishable"
    EMPTY = "empty"
    SOURCE_MATERIAL_ONLY = "source_material_only"
    EXCLUDED = "excluded"
    AMBIGUOUS = "ambiguous"
    INVALID = "invalid"


class DiscoveryEntryStatus(str, Enum):
    EXISTING_MAPPED = "existing_mapped"
    WEBSITE_PRIMARY = "website_primary"
    TRANSCRIPT_REFERENCE = "transcript_reference_only"
    LINEEMPTY = "linefolders_empty_source"
    PARTIAL_SOURCE = "linefolders_partial"
    NEW_CANDIDATE = "new_candidate"
    EXCLUDED = "excluded"
    AMBIGUOUS = "ambiguous"
    SUPPLEMENT_MAPPED = "supplement_mapped"


class SourceCompleteness(str, Enum):
    COMPLETE = "complete"
    EMPTY = "empty"
    PARTIAL = "partial"
    MISSING = "missing"
    NOT_APPLICABLE = "not_applicable"
    WEBSITE_MANAGED = "website_managed"


@dataclass
class ModuleDiscoveryInfo:
    module_number: int
    folder_name: str
    source_directory: str
    title: str
    status: ModulePublicationStatus
    warnings: list[str] = field(default_factory=list)


@dataclass
class ChapterDiscoveryInfo:
    chapter_number: int
    folder_name: str
    source_directory: str
    title: str
    warnings: list[str] = field(default_factory=list)


@dataclass
class ManifestEntry:
    area: str
    discovery_status: DiscoveryEntryStatus
    role: str
    source_markdown: str
    source_lesson_directory: str
    lesson_id: str
    slug: str
    destination_mdx: str
    destination_assets: str
    conversion_profile: str
    mapping_status: str | None = None
    source_completeness: SourceCompleteness = SourceCompleteness.NOT_APPLICABLE
    module_number: int | None = None
    module_title: str | None = None
    chapter_number: int | None = None
    chapter_title: str | None = None
    lesson_title: str | None = None
    markdown_files: list[str] = field(default_factory=list)
    asset_directories: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    baseline_classification: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "area": self.area,
            "discovery_status": self.discovery_status.value,
            "role": self.role,
            "source_markdown": self.source_markdown,
            "source_lesson_directory": self.source_lesson_directory,
            "lesson_id": self.lesson_id,
            "slug": self.slug,
            "destination_mdx": self.destination_mdx,
            "destination_assets": self.destination_assets,
            "conversion_profile": self.conversion_profile,
            "mapping_status": self.mapping_status,
            "source_completeness": self.source_completeness.value,
            "module_number": self.module_number,
            "module_title": self.module_title,
            "chapter_number": self.chapter_number,
            "chapter_title": self.chapter_title,
            "lesson_title": self.lesson_title,
            "markdown_files": self.markdown_files,
            "asset_directories": self.asset_directories,
            "warnings": self.warnings,
            "conflicts": self.conflicts,
            "baseline_classification": self.baseline_classification,
        }


@dataclass
class DiscoverySummary:
    modules_discovered: int = 0
    publishable_modules: int = 0
    source_material_only_modules: int = 0
    empty_modules: int = 0
    ambiguous_modules: int = 0
    essence_chapters: int = 0
    existing_mapped_lessons: int = 0
    new_lesson_candidates: int = 0
    website_primary_lessons: int = 0
    incomplete_source_mappings: int = 0
    excluded_markdown_files: int = 0
    ambiguous_candidates: int = 0
    slug_conflicts: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class DiscoveryManifest:
    version: int = 1
    source_root_relative: str = ""
    modules: list[ModuleDiscoveryInfo] = field(default_factory=list)
    chapters: list[ChapterDiscoveryInfo] = field(default_factory=list)
    entries: list[ManifestEntry] = field(default_factory=list)
    summary: DiscoverySummary = field(default_factory=DiscoverySummary)
    global_conflicts: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "source_root_relative": self.source_root_relative,
            "modules": [
                {
                    "module_number": m.module_number,
                    "folder_name": m.folder_name,
                    "source_directory": m.source_directory,
                    "title": m.title,
                    "status": m.status.value,
                    "warnings": m.warnings,
                }
                for m in self.modules
            ],
            "chapters": [
                {
                    "chapter_number": c.chapter_number,
                    "folder_name": c.folder_name,
                    "source_directory": c.source_directory,
                    "title": c.title,
                    "warnings": c.warnings,
                }
                for c in self.chapters
            ],
            "entries": [e.to_dict() for e in self.entries],
            "summary": self.summary.to_dict(),
            "global_conflicts": self.global_conflicts,
        }

    def sort_deterministic(self) -> None:
        self.modules.sort(key=lambda m: m.module_number)
        self.chapters.sort(key=lambda c: c.chapter_number)
        self.entries.sort(key=lambda e: (e.slug, e.source_markdown))