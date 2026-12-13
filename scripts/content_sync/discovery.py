"""
Automatic discovery of educational content under the Linefolders source root.
"""

from __future__ import annotations

import re
from pathlib import Path

from content_sync.config import ContentArea, ContentSourceConfig, get_source_config
from content_sync.discovery_config import (
    ASSET_DIRECTORY_NAMES,
    SKIP_DIRECTORY_NAMES,
    SOURCE_ONLY_EXTENSIONS,
    DiscoveryOverrides,
    load_discovery_overrides,
    validate_override_paths,
)
from content_sync.discovery_manifest import (
    ChapterDiscoveryInfo,
    DiscoveryEntryStatus,
    DiscoveryManifest,
    DiscoverySummary,
    ManifestEntry,
    ModuleDiscoveryInfo,
    ModulePublicationStatus,
    SourceCompleteness,
)
from content_sync.mapping import ContentMap, ContentMapEntry, load_content_map
from content_sync.slug_utils import (
    collision_keys,
    essence_chapter_slug,
    lesson_slug_from_name,
    module_slug,
)
from content_sync.source_resolver import (
    MarkdownRole,
    classify_markdown,
    scan_chapters,
    scan_lesson_markdown,
    scan_modules,
)

_MODULE_PREFIX_RE = re.compile(r"^\d+\s")
_CHAPTER_PREFIX_RE = re.compile(r"^\d{1,2}-")


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _source_key(source_directory: str, source_markdown: str) -> str:
    return f"{source_directory.rstrip('/')}/{source_markdown}".replace("\\", "/")


def _mapping_status_to_discovery(status: str, role: str) -> DiscoveryEntryStatus:
    if status == "website_primary":
        return DiscoveryEntryStatus.WEBSITE_PRIMARY
    if status == "transcript_reference_only":
        return DiscoveryEntryStatus.TRANSCRIPT_REFERENCE
    if status == "linefolders_empty_source":
        return DiscoveryEntryStatus.LINEEMPTY
    if status == "linefolders_partial":
        return DiscoveryEntryStatus.PARTIAL_SOURCE
    if role == "supplement":
        return DiscoveryEntryStatus.SUPPLEMENT_MAPPED
    return DiscoveryEntryStatus.EXISTING_MAPPED


def _completeness_for_source(path: Path | None, mapping_status: str) -> SourceCompleteness:
    if mapping_status == "website_primary":
        return SourceCompleteness.WEBSITE_MANAGED
    if mapping_status == "transcript_reference_only":
        return SourceCompleteness.PARTIAL
    if path is None or not path.is_file():
        return SourceCompleteness.MISSING
    if path.stat().st_size == 0:
        return SourceCompleteness.EMPTY
    return SourceCompleteness.COMPLETE


def _baseline_classification(
    completeness: SourceCompleteness,
    discovery_status: DiscoveryEntryStatus,
) -> str:
    if discovery_status == DiscoveryEntryStatus.WEBSITE_PRIMARY:
        return "website_primary"
    if discovery_status == DiscoveryEntryStatus.TRANSCRIPT_REFERENCE:
        return "transcript_reference_only"
    if discovery_status == DiscoveryEntryStatus.LINEEMPTY:
        return "empty_source"
    if discovery_status == DiscoveryEntryStatus.PARTIAL_SOURCE:
        return "partial_source"
    if completeness == SourceCompleteness.MISSING:
        return "missing_source"
    if completeness == SourceCompleteness.EMPTY:
        return "empty_source"
    return "mapped_source_present"


def _asset_dirs_for_lesson(lesson_dir: Path, source_root: Path) -> list[str]:
    found: list[str] = []
    if not lesson_dir.is_dir():
        return found
    for name in ASSET_DIRECTORY_NAMES:
        p = lesson_dir / name
        if not p.is_dir():
            continue
        if not any(p.iterdir()):
            continue
        try:
            found.append(_rel(source_root, p))
        except ValueError:
            continue
    return sorted(found)


def _iter_tree_files(base: Path, source_root: Path) -> list[Path]:
    if not base.is_dir():
        return []
    out: list[Path] = []
    for item in base.rglob("*"):
        if item.is_dir():
            if item.name in SKIP_DIRECTORY_NAMES or item.name.startswith("."):
                continue
        elif item.is_file():
            parts = item.relative_to(source_root).parts
            if any(p in SKIP_DIRECTORY_NAMES for p in parts):
                continue
            out.append(item)
    return out


def _module_publication_status(
    mod_dir: Path,
    source_root: Path,
    *,
    ambiguous: bool,
    has_mapped_lessons: bool,
) -> ModulePublicationStatus:
    if ambiguous:
        return ModulePublicationStatus.AMBIGUOUS
    if not mod_dir.is_dir():
        return ModulePublicationStatus.INVALID
    source_only_pre = 0
    for child in mod_dir.iterdir():
        if child.is_file() and child.suffix.lower() in SOURCE_ONLY_EXTENSIONS:
            source_only_pre = 1
            break

    files = _iter_tree_files(mod_dir, source_root)
    if not files and source_only_pre:
        return ModulePublicationStatus.SOURCE_MATERIAL_ONLY
    if not files:
        return ModulePublicationStatus.EMPTY
    md_educational = 0
    source_only = source_only_pre
    for f in files:
        if f.suffix.lower() in SOURCE_ONLY_EXTENSIONS:
            source_only += 1
            continue
        if f.suffix.lower() != ".md":
            continue
        rel = _rel(source_root, f)
        parent_scan_dir = f.parent
        if f.parent.name == "notes":
            parent_scan_dir = f.parent.parent
        role = classify_markdown(f, parent_scan_dir).role
        if role in (
            MarkdownRole.PRIMARY_CANDIDATE,
            MarkdownRole.ADDITIONAL_EDUCATIONAL,
            MarkdownRole.PRACTICE,
            MarkdownRole.SOLUTIONS,
            MarkdownRole.QUICK_REVISION,
            MarkdownRole.STUDY_NOTES,
        ):
            if f.stat().st_size > 0:
                md_educational += 1
    if has_mapped_lessons or md_educational > 0:
        return ModulePublicationStatus.PUBLISHABLE
    if source_only > 0 and md_educational == 0:
        return ModulePublicationStatus.SOURCE_MATERIAL_ONLY
    return ModulePublicationStatus.EMPTY


def _chapter_title(folder: str) -> str:
    return re.sub(r"^\d{1,2}-", "", folder).strip()


def _module_title(folder: str) -> str:
    return re.sub(r"^\d+\s*", "", folder).strip()


def _entry_from_map(
    entry: ContentMapEntry,
    config: ContentSourceConfig,
    source_root: Path,
) -> ManifestEntry:
    raw = entry.raw
    src_path = entry.source_markdown_path(config)
    mapping_status = entry.mapping_status
    disc = _mapping_status_to_discovery(mapping_status, entry.role)
    completeness = _completeness_for_source(src_path, mapping_status)
    lesson_dir = raw.get("source_directory", "")
    area = raw.get("area", "")
    web_area = "basic-mathematics" if area.startswith("essence") or area in (
        "summation",
        "products",
    ) else "quantum-mechanics"
    if area == "supplementary_notes":
        web_area = "quantum-mechanics"
    assets = _asset_dirs_for_lesson(
        source_root / Path(lesson_dir) if lesson_dir else source_root,
        source_root,
    )
    md_files: list[str] = []
    if lesson_dir:
        ld = source_root / Path(lesson_dir)
        if ld.is_dir():
            for f in _iter_tree_files(ld, source_root):
                if f.suffix.lower() == ".md":
                    md_files.append(_rel(source_root, f))
    md_files = sorted(set(md_files))
    return ManifestEntry(
        area=web_area,
        discovery_status=disc,
        role=entry.role,
        source_markdown=_source_key(lesson_dir, raw.get("source_markdown", ""))
        if raw.get("source_markdown")
        else "",
        source_lesson_directory=lesson_dir.replace("\\", "/") if lesson_dir else "",
        lesson_id=entry.slug,
        slug=entry.slug,
        destination_mdx=raw["destination_mdx"],
        destination_assets=raw.get("destination_assets", ""),
        conversion_profile=entry.conversion_profile,
        mapping_status=mapping_status,
        source_completeness=completeness,
        module_number=raw.get("module"),
        module_title=None,
        chapter_number=raw.get("chapter"),
        chapter_title=None,
        lesson_title=raw.get("title"),
        markdown_files=md_files,
        asset_directories=assets,
        baseline_classification=_baseline_classification(completeness, disc),
    )


def _discover_unmapped_in_lesson_dir(
    lesson_dir: Path,
    source_root: Path,
    *,
    module_number: int | None,
    module_folder: str,
    mod_slug_base: str,
    claimed: set[str],
    overrides: DiscoveryOverrides,
    existing_slug_keys: set[str],
    proposed_slug_keys: dict[str, str],
    entries: list[ManifestEntry],
    summary: DiscoverySummary,
) -> None:
    rel_lesson = _rel(source_root, lesson_dir)
    if rel_lesson in overrides.exclude_paths:
        return
    scan = scan_lesson_markdown(lesson_dir)
    for role_list in scan.by_role.values():
        for item in role_list:
            src_full = _rel(source_root, item.path)
            if src_full in claimed:
                continue
            if src_full in overrides.exclude_paths:
                summary.excluded_markdown_files += 1
                continue
            if item.path.stat().st_size == 0:
                summary.excluded_markdown_files += 1
                continue
            if item.role in (
                MarkdownRole.README,
                MarkdownRole.DEVELOPMENT_DOC,
                MarkdownRole.SOURCE_TRANSCRIPT,
                MarkdownRole.INDEX,
                MarkdownRole.EXCLUDED,
            ):
                summary.excluded_markdown_files += 1
                continue
            if item.role == MarkdownRole.PRIMARY_CANDIDATE and scan.ambiguous_primary:
                summary.ambiguous_candidates += 1
                entries.append(
                    ManifestEntry(
                        area="quantum-mechanics",
                        discovery_status=DiscoveryEntryStatus.AMBIGUOUS,
                        role="lesson",
                        source_markdown=src_full,
                        source_lesson_directory=rel_lesson,
                        lesson_id="",
                        slug="",
                        destination_mdx="",
                        destination_assets="",
                        conversion_profile="qm_lesson",
                        warnings=["Multiple primary markdown candidates in lesson folder"],
                        markdown_files=[src_full],
                        asset_directories=_asset_dirs_for_lesson(lesson_dir, source_root),
                    )
                )
                continue
            if item.role not in (
                MarkdownRole.PRIMARY_CANDIDATE,
                MarkdownRole.ADDITIONAL_EDUCATIONAL,
            ):
                summary.excluded_markdown_files += 1
                continue
            if overrides.assign_to_lesson.get(src_full):
                continue
            title = lesson_dir.name
            les_slug = overrides.slug_overrides.get(
                src_full, lesson_slug_from_name(lesson_dir.name)
            )
            mod_slug = mod_slug_base
            lesson_id = f"quantum-mechanics/{mod_slug}/{les_slug}"
            dest_mdx = f"quantum-mechanics/{mod_slug}/{les_slug}.mdx"
            dest_assets = f"quantum-mechanics/{mod_slug}/{les_slug}"
            keys = collision_keys(lesson_id, dest_mdx)
            conflicts: list[str] = []
            for k in keys:
                if k in existing_slug_keys:
                    conflicts.append(f"Collides with existing slug: {proposed_slug_keys.get(k, k)}")
                elif k in proposed_slug_keys:
                    conflicts.append(f"Duplicate proposed slug: {proposed_slug_keys[k]}")
            if conflicts:
                summary.slug_conflicts += 1
                st = DiscoveryEntryStatus.AMBIGUOUS
            else:
                for k in keys:
                    proposed_slug_keys[k] = lesson_id
                st = DiscoveryEntryStatus.NEW_CANDIDATE
                summary.new_lesson_candidates += 1
            entries.append(
                ManifestEntry(
                    area="quantum-mechanics",
                    discovery_status=st,
                    role="lesson",
                    source_markdown=src_full,
                    source_lesson_directory=rel_lesson,
                    lesson_id=lesson_id,
                    slug=lesson_id,
                    destination_mdx=dest_mdx,
                    destination_assets=dest_assets,
                    conversion_profile="qm_lesson",
                    module_number=module_number,
                    module_title=_module_title(module_folder),
                    lesson_title=title,
                    markdown_files=sorted({_rel(source_root, p) for p in lesson_dir.rglob('*.md') if p.suffix.lower()=='.md'}),
                    asset_directories=_asset_dirs_for_lesson(lesson_dir, source_root),
                    conflicts=conflicts,
                )
            )
            claimed.add(src_full)


def run_discovery(
    config: ContentSourceConfig | None = None,
    *,
    content_map: ContentMap | None = None,
    overrides: DiscoveryOverrides | None = None,
    module_filter: int | None = None,
    chapter_filter: int | None = None,
    new_only: bool = False,
) -> DiscoveryManifest:
    config = config or get_source_config()
    content_map = content_map or load_content_map()
    overrides = overrides or load_discovery_overrides()
    source_root = config.source.root
    manifest = DiscoveryManifest()
    summary = DiscoverySummary()
    entries: list[ManifestEntry] = []

    manifest.global_conflicts.extend(validate_override_paths(overrides, source_root))

    map_by_source: dict[str, ContentMapEntry] = {}
    for e in content_map.entries:
        sd = e.raw.get("source_directory", "")
        sm = e.raw.get("source_markdown", "")
        if sd and sm:
            map_by_source[_source_key(sd, sm)] = e

    existing_slug_keys: set[str] = set()
    for e in content_map.entries:
        for k in collision_keys(e.slug, e.raw["destination_mdx"]):
            existing_slug_keys.add(k)

    claimed_sources: set[str] = set()
    for e in content_map.entries:
        me = _entry_from_map(e, config, source_root)
        if module_filter is not None and me.module_number != module_filter:
            continue
        if chapter_filter is not None and me.chapter_number != chapter_filter:
            continue
        if me.source_markdown:
            claimed_sources.add(me.source_markdown)
        if not new_only:
            entries.append(me)
        if me.discovery_status == DiscoveryEntryStatus.WEBSITE_PRIMARY:
            summary.website_primary_lessons += 1
        elif me.discovery_status == DiscoveryEntryStatus.EXISTING_MAPPED:
            summary.existing_mapped_lessons += 1
        elif me.discovery_status == DiscoveryEntryStatus.SUPPLEMENT_MAPPED:
            summary.existing_mapped_lessons += 1
        elif me.discovery_status == DiscoveryEntryStatus.LINEEMPTY:
            summary.incomplete_source_mappings += 1
            summary.existing_mapped_lessons += 1
        elif me.discovery_status == DiscoveryEntryStatus.PARTIAL_SOURCE:
            summary.incomplete_source_mappings += 1
            summary.existing_mapped_lessons += 1
        else:
            summary.existing_mapped_lessons += 1
        if me.source_completeness in (
            SourceCompleteness.MISSING,
            SourceCompleteness.EMPTY,
            SourceCompleteness.PARTIAL,
        ):
            if me.discovery_status not in (
                DiscoveryEntryStatus.WEBSITE_PRIMARY,
                DiscoveryEntryStatus.TRANSCRIPT_REFERENCE,
            ):
                summary.incomplete_source_mappings += 1

    proposed_slug_keys: dict[str, str] = {}

    mod_scan = scan_modules(config)
    summary.modules_discovered = len(mod_scan.by_number)
    for num in sorted(mod_scan.by_number):
        if module_filter is not None and num != module_filter:
            continue
        paths = mod_scan.by_number[num]
        ambiguous = len(paths) > 1
        mod_dir = paths[0]
        class_rel = _rel(source_root, mod_dir)
        has_mapped = any(e.raw.get("module") == num for e in content_map.entries)
        status = _module_publication_status(
            mod_dir, source_root, ambiguous=ambiguous, has_mapped_lessons=has_mapped
        )
        warnings: list[str] = []
        if ambiguous:
            warnings.append(
                "Duplicate module folders: " + ", ".join(p.name for p in paths)
            )
            summary.ambiguous_modules += 1
        if status == ModulePublicationStatus.PUBLISHABLE:
            summary.publishable_modules += 1
        elif status == ModulePublicationStatus.SOURCE_MATERIAL_ONLY:
            summary.source_material_only_modules += 1
        elif status == ModulePublicationStatus.EMPTY:
            summary.empty_modules += 1
        manifest.modules.append(
            ModuleDiscoveryInfo(
                module_number=num,
                folder_name=mod_dir.name,
                source_directory=class_rel,
                title=_module_title(mod_dir.name),
                status=status,
                warnings=warnings,
            )
        )
        if ambiguous:
            continue
        mod_slug_base = module_slug(num, mod_dir.name)

        def _maybe_new_from_file(md: Path, lesson_container: Path, title: str) -> None:
            src_full = _rel(source_root, md)
            if src_full in claimed_sources or src_full in overrides.exclude_paths:
                return
            if md.stat().st_size == 0:
                summary.excluded_markdown_files += 1
                return
            role = classify_markdown(md, lesson_container).role
            if role in (
                MarkdownRole.README,
                MarkdownRole.DEVELOPMENT_DOC,
                MarkdownRole.SOURCE_TRANSCRIPT,
                MarkdownRole.INDEX,
                MarkdownRole.EXCLUDED,
            ):
                summary.excluded_markdown_files += 1
                return
            if role not in (MarkdownRole.PRIMARY_CANDIDATE, MarkdownRole.ADDITIONAL_EDUCATIONAL):
                summary.excluded_markdown_files += 1
                return
            les_slug = overrides.slug_overrides.get(src_full, lesson_slug_from_name(title))
            lesson_id = f"quantum-mechanics/{mod_slug_base}/{les_slug}"
            dest_mdx = f"quantum-mechanics/{mod_slug_base}/{les_slug}.mdx"
            dest_assets = f"quantum-mechanics/{mod_slug_base}/{les_slug}"
            keys = collision_keys(lesson_id, dest_mdx)
            conflicts: list[str] = []
            for k in keys:
                if k in existing_slug_keys:
                    conflicts.append(f"Collides with existing lesson id")
                elif k in proposed_slug_keys:
                    conflicts.append(f"Duplicate proposed: {proposed_slug_keys[k]}")
            if conflicts:
                summary.slug_conflicts += 1
                st = DiscoveryEntryStatus.AMBIGUOUS
            else:
                for k in keys:
                    proposed_slug_keys[k] = lesson_id
                st = DiscoveryEntryStatus.NEW_CANDIDATE
                summary.new_lesson_candidates += 1
            entries.append(
                ManifestEntry(
                    area="quantum-mechanics",
                    discovery_status=st,
                    role="lesson",
                    source_markdown=src_full,
                    source_lesson_directory=_rel(source_root, lesson_container),
                    lesson_id=lesson_id,
                    slug=lesson_id,
                    destination_mdx=dest_mdx,
                    destination_assets=dest_assets,
                    conversion_profile="qm_lesson",
                    module_number=num,
                    module_title=_module_title(mod_dir.name),
                    lesson_title=title,
                    markdown_files=[src_full],
                    asset_directories=_asset_dirs_for_lesson(lesson_container, source_root),
                    conflicts=conflicts,
                )
            )
            claimed_sources.add(src_full)

        notes_dir = mod_dir / "Notes"
        if notes_dir.is_dir():
            for md in sorted(notes_dir.glob("*.md")):
                _maybe_new_from_file(md, notes_dir, md.stem)
        for child in sorted(mod_dir.iterdir()):
            if child.is_file() and child.suffix.lower() == ".md":
                _maybe_new_from_file(child, mod_dir, child.stem)
                continue
            if not child.is_dir():
                continue
            if child.name in SKIP_DIRECTORY_NAMES or child.name == "Notes":
                continue
            _discover_unmapped_in_lesson_dir(
                child,
                source_root,
                module_number=num,
                module_folder=mod_dir.name,
                mod_slug_base=mod_slug_base,
                claimed=claimed_sources,
                overrides=overrides,
                existing_slug_keys=existing_slug_keys,
                proposed_slug_keys=proposed_slug_keys,
                entries=entries,
                summary=summary,
            )

    ch_scan = scan_chapters(config)
    summary.essence_chapters = len(ch_scan.by_number)
    for num in sorted(ch_scan.by_number):
        if chapter_filter is not None and num != chapter_filter:
            continue
        paths = ch_scan.by_number[num]
        if len(paths) > 1:
            summary.ambiguous_candidates += 1
            for p in paths:
                manifest.chapters.append(
                    ChapterDiscoveryInfo(
                        chapter_number=num,
                        folder_name=p.name,
                        source_directory=_rel(source_root, p),
                        title=_chapter_title(p.name),
                        warnings=["Duplicate chapter number"],
                    )
                )
            continue
        ch_dir = paths[0]
        mapped_ch = content_map.filter_chapter(num)
        if mapped_ch:
            claimed_sources.add(
                _source_key(
                    mapped_ch[0].raw["source_directory"],
                    mapped_ch[0].raw.get("source_markdown", ""),
                )
            )
        else:
            scan = scan_lesson_markdown(ch_dir)
            if scan.primary_resolved and scan.primary_resolved.stat().st_size > 0:
                src_full = _rel(source_root, scan.primary_resolved)
                if src_full not in claimed_sources:
                    ch_slug_seg = essence_chapter_slug(num, ch_dir.name)
                    lesson_id = f"basic-mathematics/essence-linear-algebra/{ch_slug_seg}"
                    dest_mdx = f"basic-mathematics/essence-linear-algebra/{ch_slug_seg}.mdx"
                    dest_assets = f"basic-mathematics/essence-linear-algebra/{ch_slug_seg}"
                    keys = collision_keys(lesson_id, dest_mdx)
                    conflicts = [k for k in keys if k in existing_slug_keys]
                    if conflicts:
                        summary.slug_conflicts += 1
                        st = DiscoveryEntryStatus.AMBIGUOUS
                    else:
                        st = DiscoveryEntryStatus.NEW_CANDIDATE
                        summary.new_lesson_candidates += 1
                    entries.append(
                        ManifestEntry(
                            area="basic-mathematics",
                            discovery_status=st,
                            role="lesson",
                            source_markdown=src_full,
                            source_lesson_directory=_rel(source_root, ch_dir),
                            lesson_id=lesson_id,
                            slug=lesson_id,
                            destination_mdx=dest_mdx,
                            destination_assets=dest_assets,
                            conversion_profile="essence_chapter",
                            chapter_number=num,
                            chapter_title=_chapter_title(ch_dir.name),
                            lesson_title=_chapter_title(ch_dir.name),
                            markdown_files=sorted(
                                _rel(source_root, f)
                                for f in ch_dir.rglob("*.md")
                                if f.is_file()
                            ),
                            asset_directories=_asset_dirs_for_lesson(ch_dir, source_root),
                            conflicts=[f"slug collision: {c}" for c in conflicts],
                        )
                    )
                    claimed_sources.add(src_full)
        manifest.chapters.append(
            ChapterDiscoveryInfo(
                chapter_number=num,
                folder_name=ch_dir.name,
                source_directory=_rel(source_root, ch_dir),
                title=_chapter_title(ch_dir.name),
            )
        )

    if new_only:
        entries = [e for e in entries if e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE]
    if module_filter is not None:
        entries = [
            e
            for e in entries
            if e.module_number == module_filter
            or e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE
            and e.module_number == module_filter
        ]
    if chapter_filter is not None:
        entries = [
            e
            for e in entries
            if e.chapter_number == chapter_filter
            or e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE
            and e.chapter_number == chapter_filter
        ]

    manifest.entries = entries
    manifest.summary = summary
    manifest.sort_deterministic()
    return manifest