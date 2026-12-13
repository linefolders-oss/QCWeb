"""Asset plan construction, staging execution, and embed audit."""

from __future__ import annotations

import shutil
from pathlib import Path

from content_sync.asset_discovery import (
    build_manifest_entry,
    discover_lesson_asset_files,
    lesson_source_directory,
    windows_collision_key,
    sha256_bytes,
    sha256_file,
    destination_assets_rel,
)
from content_sync.asset_manifest import (
    AssetComparisonStatus,
    AssetManifest,
    AssetManifestEntry,
    AssetPreviewSummary,
    AssetProcessing,
    AssetType,
    EmbedFileAudit,
    SharedAssetStatus,
)
from content_sync.assets import copy_and_patch_html, prepare_html_content
from content_sync.config import ContentSourceConfig
from content_sync.discovery import run_discovery
from content_sync.discovery_manifest import DiscoveryEntryStatus
from content_sync.mapping import ContentMap, ContentMapEntry, load_content_map
from content_sync.migration_paths import shared_embed_root
from content_sync.staging import assert_safe_staging_root, staging_layout

_PROJECT = Path(__file__).resolve().parents[2]

EMBED_FILES = ("qm-embed-child.js", "qm-embed-host.js", "qm-embed.css")


def _manifest_dirs_for_slug(discovery, slug: str) -> list[str]:
    for me in discovery.entries:
        if me.lesson_id == slug or me.slug == slug:
            return list(me.asset_directories)
    return []


def select_lesson_entries(
    content_map: ContentMap,
    *,
    module: int | None = None,
    chapter: int | None = None,
    lesson: str | None = None,
    all_entries: bool = False,
    include_new: bool = False,
    discovery_manifest=None,
) -> list[ContentMapEntry]:
    if all_entries:
        entries = content_map.trackable_lesson_entries()
    elif lesson:
        entries = [e for e in content_map.trackable_lesson_entries() if e.slug == lesson]
    elif module is not None:
        entries = content_map.filter_module(module)
    elif chapter is not None:
        entries = content_map.filter_chapter(chapter)
    else:
        entries = []

    selected = [
        e
        for e in entries
        if e.mapping_status not in ("website_primary", "transcript_reference_only")
    ]

    if include_new and discovery_manifest is not None:
        pass  # new candidates handled separately in plan builder
    return selected


def build_asset_manifest(
    config: ContentSourceConfig,
    *,
    project_root: Path | None = None,
    module: int | None = None,
    chapter: int | None = None,
    lesson: str | None = None,
    all_entries: bool = False,
    include_new: bool = False,
) -> AssetManifest:
    root = project_root or _PROJECT
    content_map = load_content_map()
    discovery = run_discovery(
        config,
        module_filter=module,
        chapter_filter=chapter,
        new_only=False,
    )

    manifest = AssetManifest(source_root_relative=str(config.source.root.name))
    lesson_entries = select_lesson_entries(
        content_map,
        module=module,
        chapter=chapter,
        lesson=lesson,
        all_entries=all_entries,
    )

    scoped = all_entries or module is not None or chapter is not None or bool(lesson)
    if not scoped:
        manifest.global_conflicts.append("Specify --module, --chapter, --lesson, or --all")
        return manifest

    # merge duplicate destinations
    by_dest: dict[str, AssetManifestEntry] = {}
    dest_owners: dict[str, set[str]] = {}
    collision_keys: dict[str, str] = {}

    def add_entry(entry: AssetManifestEntry) -> None:
        key = entry.destination
        win_key = windows_collision_key(entry.destination)
        if win_key in collision_keys and collision_keys[win_key] != entry.destination:
            entry.conflicts.append(f"case_insensitive_collision:{collision_keys[win_key]}")
            manifest.summary.destination_conflicts += 1
        else:
            collision_keys[win_key] = entry.destination

        if key in by_dest:
            existing = by_dest[key]
            if existing.source_sha256 != entry.source_sha256:
                existing.conflicts.append(f"destination_conflict:{entry.source}")
                entry.conflicts.append(f"destination_conflict:{existing.source}")
                existing.comparison_status = AssetComparisonStatus.CONFLICT
                entry.comparison_status = AssetComparisonStatus.CONFLICT
                manifest.summary.destination_conflicts += 1
            existing.associated_lesson_ids = sorted(
                set(existing.associated_lesson_ids) | set(entry.associated_lesson_ids)
            )
            if len(existing.associated_lesson_ids) > 1:
                existing.shared = SharedAssetStatus.SHARED
            return
        by_dest[key] = entry
        dest_owners.setdefault(key, set()).add(entry.owner_lesson_id)

    asset_dirs_seen: set[str] = set()

    for lesson in lesson_entries:
        manifest.summary.lessons_inspected += 1
        lesson_dir = lesson_source_directory(lesson, config)
        if lesson_dir is None:
            continue
        extra_dirs = _manifest_dirs_for_slug(discovery, lesson.slug)
        files, dirs_used, warns = discover_lesson_asset_files(
            lesson, config, extra_asset_dirs=extra_dirs
        )
        asset_dirs_seen |= dirs_used
        for w in warns:
            if w.startswith("missing_dependency") or "missing_dependency" in w:
                manifest.summary.missing_dependencies += 1

        if not files and lesson.mapping_status == "linefolders_empty_source":
            continue
        for src in files:
            me = build_manifest_entry(src, lesson, config, lesson_dir, root)
            me.warnings.extend(w for w in warns if not w.startswith("dependency_outside"))
            add_entry(me)

    if include_new:
        for me in discovery.entries:
            if me.discovery_status != DiscoveryEntryStatus.NEW_CANDIDATE:
                continue
            if not me.destination_assets or not me.source_lesson_directory:
                continue
            lesson_dir = config.source.root / me.source_lesson_directory
            pseudo = ContentMapEntry(
                raw={
                    "slug": me.lesson_id or me.slug,
                    "destination_assets": me.destination_assets,
                    "source_directory": me.source_lesson_directory,
                    "module": me.module_number,
                    "chapter": me.chapter_number,
                    "mapping_status": "new_candidate",
                }
            )
            manifest.summary.lessons_inspected += 1
            files, dirs_used, _ = discover_lesson_asset_files(pseudo, config)
            asset_dirs_seen |= dirs_used
            for src in files:
                add_entry(build_manifest_entry(src, pseudo, config, lesson_dir, root))

    manifest.entries = sorted(by_dest.values(), key=lambda e: (e.destination, e.source))
    manifest.summary.asset_directories = len(asset_dirs_seen)
    _apply_shared_module_flags(manifest)
    _summarize_entries(manifest)
    manifest.embed_audit = audit_global_embed(config, root)
    manifest.audit_notes.extend(_audit_unreferenced_public(root, manifest))
    return manifest


def _apply_shared_module_flags(manifest: AssetManifest) -> None:
    owners_by_dest: dict[str, set[str]] = {}
    for e in manifest.entries:
        owners_by_dest.setdefault(e.destination, set()).update(e.associated_lesson_ids)
    for e in manifest.entries:
        owners = owners_by_dest.get(e.destination, set())
        if len(owners) > 1:
            dest_assets = "/".join(e.destination.split("/")[:-1])
            if e.destination.split("/")[-2:] == ["assets", e.destination.split("/")[-1]] or (
                "/assets/" in e.destination or e.destination.endswith("/assets")
            ):
                e.shared = SharedAssetStatus.MODULE_SHARED
            else:
                e.shared = SharedAssetStatus.SHARED


def _summarize_entries(manifest: AssetManifest) -> None:
    s = manifest.summary
    for e in manifest.entries:
        if e.asset_type == AssetType.HTML:
            s.html_demonstrations += 1
        elif e.asset_type == AssetType.IMAGE:
            s.images += 1
        elif e.asset_type == AssetType.JAVASCRIPT:
            s.javascript_files += 1
        elif e.asset_type == AssetType.CSS:
            s.css_files += 1
        else:
            s.other_supported += 1

        if e.comparison_status == AssetComparisonStatus.IDENTICAL:
            s.identical_assets += 1
        elif e.comparison_status == AssetComparisonStatus.NEW_ASSET:
            s.new_assets += 1
        elif e.comparison_status in (
            AssetComparisonStatus.PREPARED_DIFFERENCE,
            AssetComparisonStatus.WEBSITE_MODIFIED,
        ):
            s.prepared_differences += 1
        if e.shared in (SharedAssetStatus.SHARED, SharedAssetStatus.MODULE_SHARED):
            s.shared_assets += 1
        if e.comparison_status == AssetComparisonStatus.WEBSITE_MANAGED:
            s.website_managed += 1


def audit_global_embed(config: ContentSourceConfig, project_root: Path) -> list[EmbedFileAudit]:
    audits: list[EmbedFileAudit] = []
    src_embed = shared_embed_root(config)
    dst_embed = project_root / "public" / "embed"
    for name in EMBED_FILES:
        src = src_embed / name
        dst = dst_embed / name
        audit = EmbedFileAudit(filename=name, destination_path=f"embed/{name}")
        if src.is_file():
            audit.source_path = str(src.relative_to(config.source.root)).replace("\\", "/")
            audit.source_sha256 = sha256_file(src)
        if dst.is_file():
            audit.destination_sha256 = sha256_file(dst)
        if src.is_file() and dst.is_file():
            if audit.source_sha256 == audit.destination_sha256:
                audit.comparison_status = AssetComparisonStatus.IDENTICAL
            else:
                audit.comparison_status = AssetComparisonStatus.PREPARED_DIFFERENCE
                audit.notes = "Linefolders and production differ; production embed helpers remain website-managed."
        elif dst.is_file():
            audit.comparison_status = AssetComparisonStatus.WEBSITE_MANAGED
            audit.notes = "Production embed helper; do not overwrite from Linefolders without review."
        elif src.is_file():
            audit.comparison_status = AssetComparisonStatus.MISSING_DESTINATION
        audits.append(audit)
    return audits


def _audit_unreferenced_public(project_root: Path, manifest: AssetManifest) -> list[str]:
    notes: list[str] = []
    planned = {e.destination.replace("\\", "/") for e in manifest.entries}
    public = project_root / "public"
    html_count_site = 0
    html_count_planned = sum(1 for e in manifest.entries if e.asset_type == AssetType.HTML)
    for p in public.rglob("*.html"):
        if "embed" in p.parts:
            continue
        rel = p.relative_to(public).as_posix()
        html_count_site += 1
        if rel not in planned and "quantum-mechanics" in rel or "basic-mathematics" in rel:
            pass
    notes.append(
        f"public_html_files_excluding_embed:{html_count_site}; "
        f"planned_html_from_source:{html_count_planned}"
    )
    return notes


def execute_manifest_to_staging(
    manifest: AssetManifest,
    staging_root: Path,
    config: ContentSourceConfig,
    *,
    project_root: Path | None = None,
) -> int:
    root = project_root or _PROJECT
    safe = assert_safe_staging_root(staging_root, root)
    _, public_root = staging_layout(safe)
    copied = 0
    for entry in manifest.entries:
        if entry.comparison_status == AssetComparisonStatus.EXCLUDED:
            continue
        if entry.processing == AssetProcessing.WEBSITE_MANAGED:
            continue
        src = config.source.root / entry.source
        if not src.is_file():
            entry.warnings.append("staging_skip_missing_source")
            continue
        dest = public_root / entry.destination
        dest.parent.mkdir(parents=True, exist_ok=True)
        if entry.asset_type == AssetType.HTML:
            copy_and_patch_html(src, dest)
        else:
            shutil.copy2(src, dest)
        copied += 1
    return copied


def verify_html_embed_protocol(staged_html: Path) -> list[str]:
    """Static checks for production embed child script and resize hooks."""
    issues: list[str] = []
    if not staged_html.is_file():
        return ["missing_file"]
    text = staged_html.read_text(encoding="utf-8", errors="replace")
    if "/embed/qm-embed-child.js" not in text and "qm-embed-child.js" not in text:
        issues.append("missing_qm_embed_child")
    if text.count('src="/embed/qm-embed-child.js"') > 1 or text.count("qm-embed-child.js") > 3:
        issues.append("possible_duplicate_embed_script")
    patched = prepare_html_content(text)
    if patched != prepare_html_content(patched):
        issues.append("html_patch_not_idempotent")
    return issues