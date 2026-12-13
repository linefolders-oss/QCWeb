"""Orchestrate read-only asset synchronization preview."""

from __future__ import annotations

import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from content_sync.asset_sync import (
    build_asset_manifest,
    execute_manifest_to_staging,
    verify_html_embed_protocol,
)
from content_sync.asset_validation import (
    ValidationReport,
    manifest_publication_ready,
    validate_generated_mdx,
    validate_manifest_entries,
)
from content_sync.config import ContentSourceConfig, get_source_config
from content_sync.mapping import load_content_map, validate_content_map
from content_sync.migration_preview import _convert_entry_body, _convert_source_at_path
from content_sync.migration_paths import set_migration_source_root
from content_sync.staging import assert_safe_staging_root, staging_layout

_PROJECT = Path(__file__).resolve().parents[2]


@dataclass
class AssetPreviewReport:
    manifest: object
    validation: ValidationReport | None = None
    staged_files: int = 0
    staging_path: str | None = None
    html_protocol_issues: list[str] = field(default_factory=list)
    publication_ready: bool = False
    map_issues: list[str] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        m = self.manifest
        if getattr(m, "global_conflicts", None):
            if m.global_conflicts:
                return 2
        if m.summary.destination_conflicts:
            return 2
        if self.validation and self.validation.invalid_count:
            return 4
        if self.html_protocol_issues:
            return 4
        if not self.publication_ready and (self.validation or self.staged_files):
            return 4
        return 0


def run_asset_preview(
    *,
    source_root: str | Path | None = None,
    project_root: Path | None = None,
    module: int | None = None,
    chapter: int | None = None,
    lesson: str | None = None,
    all_entries: bool = False,
    include_new: bool = False,
    stage_output: str | Path | None = None,
    stage_in_memory: bool = True,
) -> AssetPreviewReport:
    set_migration_source_root(source_root)
    config = get_source_config(source_root)
    root = project_root or _PROJECT
    content_map = validate_content_map(load_content_map(), config, project_root=root)
    report = AssetPreviewReport(
        manifest=None,
        map_issues=list(content_map.issues),
    )

    if not config.source.exists():
        report.map_issues.append(f"Source root not found: {config.source.root}")
        return report

    manifest = build_asset_manifest(
        config,
        project_root=root,
        module=module,
        chapter=chapter,
        lesson=lesson,
        all_entries=all_entries,
        include_new=include_new,
    )
    report.manifest = manifest
    validate_manifest_entries(manifest)

    validations: list = []
    content_map_full = load_content_map()
    lessons = content_map_full.trackable_lesson_entries()
    if lesson:
        lessons = [e for e in lessons if e.slug == lesson]
    elif module is not None:
        lessons = content_map_full.filter_module(module)
    elif chapter is not None:
        lessons = content_map_full.filter_chapter(chapter)
    elif not all_entries:
        lessons = []

    staged_public = None
    staging_dir = None
    cleanup: tempfile.TemporaryDirectory[str] | None = None

    try:
        if stage_output:
            safe = assert_safe_staging_root(Path(stage_output), root)
            staging_dir = safe
            report.staging_path = str(safe)
            report.staged_files = execute_manifest_to_staging(
                manifest, safe, config, project_root=root
            )
            _, staged_public = staging_layout(safe)
        elif stage_in_memory and manifest.entries:
            cleanup = tempfile.TemporaryDirectory(prefix="qm-asset-preview-")
            staging_dir = Path(cleanup.name)
            report.staging_path = staging_dir.as_posix()
            report.staged_files = execute_manifest_to_staging(
                manifest, staging_dir, config, project_root=root
            )
            _, staged_public = staging_layout(staging_dir)

        production_public = root / "public"

        for lesson in lessons:
            if lesson.mapping_status in ("website_primary", "transcript_reference_only"):
                continue
            src = lesson.source_markdown_path(config)
            if src is None or not src.is_file():
                continue
            try:
                body, _ = _convert_entry_body(lesson, src, config)
            except Exception:
                continue
            manifest.summary.html_embed_references += len(
                __import__("re").findall(r"<LessonEmbed", body)
            )
            vals = validate_generated_mdx(
                lesson.slug,
                body,
                manifest,
                staged_public=staged_public,
                production_public=production_public,
            )
            validations.extend(vals)

        if staged_public:
            for entry in manifest.entries:
                if entry.asset_type.value != "html":
                    continue
                staged_html = staged_public / entry.destination
                issues = verify_html_embed_protocol(staged_html)
                for issue in issues:
                    report.html_protocol_issues.append(f"{entry.destination}:{issue}")

        for v in validations:
            if v.valid:
                manifest.summary.valid_references += 1
            else:
                manifest.summary.invalid_references += 1

        report.validation = ValidationReport(
            results=validations,
            publication_ready=manifest_publication_ready(manifest, validations),
        )
        report.publication_ready = report.validation.publication_ready
    finally:
        if cleanup and not stage_output:
            cleanup.cleanup()

    manifest.summary.production_files_modified = 0
    return report