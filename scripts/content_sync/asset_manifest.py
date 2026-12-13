"""Structured asset synchronization manifest."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AssetType(str, Enum):
    HTML = "html"
    IMAGE = "image"
    JAVASCRIPT = "javascript"
    CSS = "css"
    DATA = "data"
    FONT = "font"
    OTHER = "other"


class AssetProcessing(str, Enum):
    COPY = "copy"
    PATCH_AND_COPY = "patch_and_copy"
    REFERENCE_ONLY = "reference_only"
    EXCLUDED = "excluded"
    WEBSITE_MANAGED = "website_managed"


class AssetComparisonStatus(str, Enum):
    IDENTICAL = "identical"
    NEW_ASSET = "new_asset"
    PREPARED_DIFFERENCE = "prepared_difference"
    WEBSITE_MODIFIED = "website_modified"
    MISSING_SOURCE = "missing_source"
    MISSING_DESTINATION = "missing_destination"
    SHARED_ASSET = "shared_asset"
    WEBSITE_MANAGED = "website_managed"
    EXCLUDED = "excluded"
    CONFLICT = "conflict"
    UNSUPPORTED_REFERENCE = "unsupported_reference"


class SharedAssetStatus(str, Enum):
    OWNED = "owned"
    SHARED = "shared"
    MODULE_SHARED = "module_shared"
    GLOBAL_EMBED = "global_embed"
    UNREFERENCED = "unreferenced"


@dataclass
class AssetManifestEntry:
    source: str
    destination: str
    asset_type: AssetType
    processing: AssetProcessing
    owner_lesson_id: str
    associated_lesson_ids: list[str] = field(default_factory=list)
    module_number: int | None = None
    chapter_number: int | None = None
    shared: SharedAssetStatus = SharedAssetStatus.OWNED
    comparison_status: AssetComparisonStatus = AssetComparisonStatus.NEW_ASSET
    source_size: int | None = None
    source_sha256: str | None = None
    prepared_sha256: str | None = None
    destination_sha256: str | None = None
    destination_exists: bool = False
    dependencies: list[dict[str, str]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    validation_status: str = "pending"

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "destination": self.destination,
            "asset_type": self.asset_type.value,
            "processing": self.processing.value,
            "owner": self.owner_lesson_id,
            "associated_lesson_ids": self.associated_lesson_ids,
            "module_number": self.module_number,
            "chapter_number": self.chapter_number,
            "shared": self.shared.value,
            "status": self.comparison_status.value,
            "source_size": self.source_size,
            "source_sha256": self.source_sha256,
            "prepared_sha256": self.prepared_sha256,
            "destination_sha256": self.destination_sha256,
            "destination_exists": self.destination_exists,
            "dependencies": self.dependencies,
            "warnings": self.warnings,
            "conflicts": self.conflicts,
            "validation_status": self.validation_status,
        }


@dataclass
class EmbedFileAudit:
    filename: str
    source_path: str | None = None
    destination_path: str = "embed/"
    comparison_status: AssetComparisonStatus = AssetComparisonStatus.WEBSITE_MANAGED
    source_sha256: str | None = None
    destination_sha256: str | None = None
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "filename": self.filename,
            "source_path": self.source_path,
            "destination_path": self.destination_path,
            "status": self.comparison_status.value,
            "source_sha256": self.source_sha256,
            "destination_sha256": self.destination_sha256,
            "notes": self.notes,
        }


@dataclass
class AssetPreviewSummary:
    lessons_inspected: int = 0
    asset_directories: int = 0
    html_demonstrations: int = 0
    images: int = 0
    javascript_files: int = 0
    css_files: int = 0
    other_supported: int = 0
    identical_assets: int = 0
    new_assets: int = 0
    prepared_differences: int = 0
    shared_assets: int = 0
    website_managed: int = 0
    missing_dependencies: int = 0
    destination_conflicts: int = 0
    html_embed_references: int = 0
    valid_references: int = 0
    invalid_references: int = 0
    production_files_modified: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class AssetManifest:
    version: int = 1
    source_root_relative: str = ""
    entries: list[AssetManifestEntry] = field(default_factory=list)
    embed_audit: list[EmbedFileAudit] = field(default_factory=list)
    summary: AssetPreviewSummary = field(default_factory=AssetPreviewSummary)
    global_conflicts: list[str] = field(default_factory=list)
    audit_notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "source_root_relative": self.source_root_relative,
            "entries": [e.to_dict() for e in self.entries],
            "embed_audit": [e.to_dict() for e in self.embed_audit],
            "summary": self.summary.to_dict(),
            "global_conflicts": self.global_conflicts,
            "audit_notes": self.audit_notes,
        }

    def sort_deterministic(self) -> None:
        self.entries.sort(key=lambda e: (e.destination, e.source))
        self.embed_audit.sort(key=lambda e: e.filename)