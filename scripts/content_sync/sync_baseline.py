"""Conservative baseline classification and state initialization (MDX/public untouched)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from content_sync.config import ContentSourceConfig, get_source_config
from content_sync.mapping import ContentMap, ContentMapEntry, load_content_map
from content_sync.migration_preview import (
    DiffClass,
    PreviewReport,
    PreviewResult,
    _convert_entry_body,
    _normalize_for_compare,
    run_preview,
)
from content_sync.sync_fingerprints import converter_fingerprint, mapping_fingerprint
from content_sync.sync_state import LessonSyncRecord, SyncState, empty_state
from content_sync.asset_discovery import sha256_file

_PROJECT = Path(__file__).resolve().parents[2]


CLASS_WEBSITE_MANAGED = "website_managed"
CLASS_EMPTY_SOURCE = "empty_source"
CLASS_PARTIAL_SOURCE = "partial_source"
CLASS_TRANSCRIPT_ONLY = "transcript_reference_only"
CLASS_DIVERGENT_PROTECTED = "divergent_protected"
CLASS_EQUIVALENT_SOURCE_MANAGED = "equivalent_source_managed"
CLASS_SOURCE_MANAGED = "source_managed"
CLASS_MISSING_SOURCE = "missing_source"
CLASS_UNVERIFIED = "unverified"
CLASS_NEW_CANDIDATE = "new_candidate"


@dataclass
class BaselineSummary:
    equivalent_source_managed: int = 0
    divergent_protected: int = 0
    website_managed: int = 0
    empty_source: int = 0
    partial_source: int = 0
    transcript_only: int = 0
    missing_source: int = 0
    unverified: int = 0
    invalid_reference: int = 0


def _body_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _classify_entry(
    entry: ContentMapEntry,
    config: ContentSourceConfig,
    project_root: Path,
    preview: PreviewResult | None,
) -> str:
    status = entry.mapping_status
    if status == "website_primary":
        return CLASS_WEBSITE_MANAGED
    if status == "transcript_reference_only":
        return CLASS_TRANSCRIPT_ONLY
    if status == "linefolders_empty_source":
        return CLASS_EMPTY_SOURCE
    if status == "linefolders_partial":
        return CLASS_PARTIAL_SOURCE

    if preview is None:
        return CLASS_UNVERIFIED

    if preview.classification == DiffClass.MISSING_SOURCE:
        return CLASS_MISSING_SOURCE
    if preview.classification in (DiffClass.INCOMPLETE_SOURCE, DiffClass.PLACEHOLDER):
        return CLASS_PARTIAL_SOURCE
    if preview.classification == DiffClass.WEBSITE_PRIMARY:
        return CLASS_WEBSITE_MANAGED
    if preview.classification == DiffClass.IDENTICAL:
        return CLASS_EQUIVALENT_SOURCE_MANAGED
    if preview.classification in (
        DiffClass.BODY_DIFFERENCE,
        DiffClass.FORMATTING_ONLY,
        DiffClass.FRONTMATTER_ONLY,
        DiffClass.FRONTMATTER_AND_IMPORTS,
    ):
        return CLASS_DIVERGENT_PROTECTED
    return CLASS_UNVERIFIED


def build_baseline_state(
    config: ContentSourceConfig | None = None,
    *,
    project_root: Path | None = None,
    content_map: ContentMap | None = None,
) -> tuple[SyncState, BaselineSummary, PreviewReport]:
    config = config or get_source_config()
    root = project_root or _PROJECT
    content_map = content_map or load_content_map()
    preview_report = run_preview(source_root=config.source.root, all_entries=True)
    preview_by_slug = {r.slug: r for r in preview_report.results}

    state = empty_state()
    summary = BaselineSummary()

    for entry in content_map.trackable_lesson_entries():
        pr = preview_by_slug.get(entry.slug)
        classification = _classify_entry(entry, config, root, pr)
        src = entry.source_markdown_path(config)
        source_hash = sha256_file(src) if src and src.is_file() else None
        prepared_hash = None
        if src and src.is_file() and classification not in (
            CLASS_EMPTY_SOURCE,
            CLASS_WEBSITE_MANAGED,
            CLASS_TRANSCRIPT_ONLY,
        ):
            try:
                body, _ = _convert_entry_body(entry, src, config)
                prepared_hash = _body_sha256(_normalize_for_compare(body))
            except Exception:
                pass

        dest_mdx = entry.destination_mdx_path(root)
        published_hash = sha256_file(dest_mdx) if dest_mdx.is_file() else None

        record = LessonSyncRecord(
            lesson_id=entry.slug,
            area=entry.raw.get("area", ""),
            module=entry.raw.get("module"),
            chapter=entry.raw.get("chapter"),
            classification=classification,
            conversion_profile=entry.conversion_profile,
            source_directory=entry.raw.get("source_directory", ""),
            source_markdown=entry.raw.get("source_markdown", ""),
            destination_mdx=entry.raw["destination_mdx"],
            destination_assets=entry.raw.get("destination_assets", ""),
            source_sha256=source_hash,
            prepared_body_sha256=prepared_hash,
            published_mdx_sha256=published_hash,
            sync_status="baseline_recorded",
        )
        state.lessons[entry.slug] = record

        if classification == CLASS_EQUIVALENT_SOURCE_MANAGED:
            summary.equivalent_source_managed += 1
        elif classification == CLASS_DIVERGENT_PROTECTED:
            summary.divergent_protected += 1
        elif classification == CLASS_WEBSITE_MANAGED:
            summary.website_managed += 1
        elif classification == CLASS_EMPTY_SOURCE:
            summary.empty_source += 1
        elif classification == CLASS_PARTIAL_SOURCE:
            summary.partial_source += 1
        elif classification == CLASS_TRANSCRIPT_ONLY:
            summary.transcript_only += 1
        elif classification == CLASS_MISSING_SOURCE:
            summary.missing_source += 1
        else:
            summary.unverified += 1

    state.converter_fingerprint = converter_fingerprint()
    state.mapping_fingerprint = mapping_fingerprint()
    return state, summary, preview_report