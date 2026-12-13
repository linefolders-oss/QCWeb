"""Read-only incremental synchronization planning."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from content_sync.asset_planning import (
    asset_blocking_conflicts,
    assets_aligned_for_skip,
    assets_need_file_apply,
    assets_need_fingerprint_init,
)
from content_sync.asset_discovery import sha256_file
from content_sync.asset_sync import build_asset_manifest
from content_sync.asset_validation import validate_generated_mdx, manifest_publication_ready
from content_sync.asset_preview import run_asset_preview
from content_sync.config import ContentSourceConfig, get_source_config
from content_sync.discovery import run_discovery
from content_sync.discovery_manifest import DiscoveryEntryStatus
from content_sync.mapping import ContentMapEntry, load_content_map
from content_sync.migration_preview import _convert_entry_body, _normalize_for_compare
from content_sync.sync_baseline import (
    CLASS_NEW_CANDIDATE,
    CLASS_DIVERGENT_PROTECTED,
    CLASS_EMPTY_SOURCE,
    CLASS_EQUIVALENT_SOURCE_MANAGED,
    CLASS_PARTIAL_SOURCE,
    CLASS_SOURCE_MANAGED,
    CLASS_TRANSCRIPT_ONLY,
    CLASS_WEBSITE_MANAGED,
)
from content_sync.sync_conflicts import (
    SOURCE_MANAGED_CLASSIFICATIONS,
    load_resolutions,
    resolution_allows_initial_adopt,
)
from content_sync.sync_state import LessonSyncRecord
from content_sync.sync_fingerprints import converter_fingerprint, mapping_fingerprint
from content_sync.content_registry import entries_by_slug, load_registry
from content_sync.paths import resolve_registry_path
from content_sync.sync_state import SyncState, load_sync_state

_PROJECT = Path(__file__).resolve().parents[2]


class SyncOpType(str, Enum):
    CREATE = "create"
    UPDATE = "update"
    SKIP_UNCHANGED = "skip_unchanged"
    PROTECTED = "protected"
    CONFLICT = "conflict"
    MISSING_SOURCE = "missing_source"
    INVALID_REFERENCE = "invalid_reference"
    REQUIRES_REVIEW = "requires_review"


@dataclass
class SyncOperation:
    op_type: SyncOpType
    lesson_id: str
    destination_mdx: str = ""
    source_markdown: str = ""
    reason: str = ""
    source_sha256: str | None = None
    prepared_sha256: str | None = None
    published_sha256: str | None = None
    recorded_source_sha256: str | None = None
    recorded_published_sha256: str | None = None
    blocking: bool = False
    asset_destinations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "op_type": self.op_type.value,
            "lesson_id": self.lesson_id,
            "destination_mdx": self.destination_mdx,
            "source_markdown": self.source_markdown,
            "reason": self.reason,
            "source_sha256": self.source_sha256,
            "prepared_sha256": self.prepared_sha256,
            "published_sha256": self.published_sha256,
            "blocking": self.blocking,
        }


@dataclass
class SyncPlan:
    operations: list[SyncOperation] = field(default_factory=list)
    asset_manifest: object | None = None
    validation_publication_ready: bool = False
    fingerprint_changed: bool = False
    scope_lesson_ids: list[str] = field(default_factory=list)

    @property
    def blocking_count(self) -> int:
        return sum(1 for o in self.operations if o.blocking)


def _body_sha(text: str) -> str:
    return hashlib.sha256(_normalize_for_compare(text).encode()).hexdigest()


def _destination_drifts(published_hash: str | None, recorded_pub: str | None) -> bool:
    return (
        published_hash is not None
        and recorded_pub is not None
        and published_hash != recorded_pub
    )


def _source_drifts(source_hash: str | None, recorded_src: str | None) -> bool:
    if recorded_src is None:
        return True
    return source_hash != recorded_src


def _lesson_matches_sync_state(
    rec: LessonSyncRecord | None,
    *,
    source_hash: str | None,
    published_hash: str | None,
    prepared_hash: str | None,
) -> bool:
    if not rec:
        return False
    if not rec.source_sha256 or not rec.published_mdx_sha256:
        return False
    if source_hash and rec.source_sha256 != source_hash:
        return False
    if published_hash and rec.published_mdx_sha256 != published_hash:
        return False
    if prepared_hash and rec.prepared_body_sha256 and rec.prepared_body_sha256 != prepared_hash:
        return False
    return True


def _filter_entries(
    *,
    module: int | None,
    chapter: int | None,
    lesson: str | None,
    new_only: bool,
    all_entries: bool,
):
    cm = load_content_map()
    entries = cm.trackable_lesson_entries()
    if lesson:
        entries = [e for e in entries if e.slug == lesson]
    elif module is not None:
        entries = [e for e in cm.filter_module(module)]
    elif chapter is not None:
        entries = [e for e in cm.filter_chapter(chapter)]
    elif not all_entries:
        entries = []

    if new_only:
        disc = run_discovery(get_source_config(), new_only=True)
        new_slugs = {e.lesson_id for e in disc.entries if e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE}
        entries = [e for e in entries if e.slug in new_slugs]

    return entries


def _discovery_new_pseudo_entries(module: int | None) -> list[ContentMapEntry]:
    disc = run_discovery(get_source_config(), module_filter=module, new_only=True)
    pseudo: list[ContentMapEntry] = []
    for me in disc.entries:
        if me.discovery_status != DiscoveryEntryStatus.NEW_CANDIDATE:
            continue
        lesson_dir = me.source_lesson_directory.replace("\\", "/")
        md_full = me.source_markdown.replace("\\", "/")
        if md_full.startswith(lesson_dir + "/"):
            rel_md = md_full[len(lesson_dir) + 1 :]
        else:
            rel_md = Path(md_full).name
        pseudo.append(
            ContentMapEntry(
                raw={
                    "slug": me.lesson_id or me.slug,
                    "area": me.area,
                    "module": me.module_number,
                    "chapter": me.chapter_number,
                    "role": "lesson",
                    "conversion_profile": me.conversion_profile,
                    "source_directory": lesson_dir,
                    "source_markdown": rel_md,
                    "destination_mdx": me.destination_mdx,
                    "destination_assets": me.destination_assets,
                    "mapping_status": "new_candidate",
                    "title": me.lesson_title or "",
                }
            )
        )
    return pseudo


def build_sync_plan(
    config: ContentSourceConfig | None = None,
    *,
    project_root: Path | None = None,
    state: SyncState | None = None,
    module: int | None = None,
    chapter: int | None = None,
    lesson: str | None = None,
    new_only: bool = False,
    all_entries: bool = False,
) -> SyncPlan:
    config = config or get_source_config()
    root = project_root or _PROJECT
    state = state or load_sync_state()
    plan = SyncPlan()
    resolutions = load_resolutions()

    if state is None:
        plan.operations.append(
            SyncOperation(
                SyncOpType.REQUIRES_REVIEW,
                lesson_id="*",
                reason="sync_state missing; run --init-baseline --apply first",
                blocking=True,
            )
        )
        return plan

    fp_changed = (
        state.converter_fingerprint != converter_fingerprint()
        or state.mapping_fingerprint != mapping_fingerprint()
    )
    plan.fingerprint_changed = fp_changed

    entries = _filter_entries(
        module=module,
        chapter=chapter,
        lesson=lesson,
        new_only=new_only,
        all_entries=all_entries,
    )
    if new_only or (module is not None and not entries):
        entries = entries + _discovery_new_pseudo_entries(module)
        if lesson:
            entries = [e for e in entries if e.slug == lesson]
    if not entries and not all_entries and not lesson and module is None and chapter is None:
        plan.operations.append(
            SyncOperation(
                SyncOpType.REQUIRES_REVIEW,
                lesson_id="*",
                reason="no scope specified",
                blocking=True,
            )
        )
        return plan

    plan.scope_lesson_ids = [e.slug for e in entries]
    registered_by_slug = entries_by_slug(load_registry(resolve_registry_path()))

    # Asset validation for scope
    asset_report = run_asset_preview(
        source_root=config.source.root,
        project_root=root,
        module=module,
        chapter=chapter,
        lesson=lesson,
        all_entries=all_entries,
        include_new=new_only,
        stage_in_memory=False,
    )
    plan.asset_manifest = asset_report.manifest
    plan.validation_publication_ready = asset_report.publication_ready

    invalid_by_lesson: dict[str, list[str]] = {}
    if asset_report.validation:
        for v in asset_report.validation.results:
            if not v.valid:
                invalid_by_lesson.setdefault(v.lesson_slug, []).append(v.reference)

    for entry in entries:
        rec = state.lessons.get(entry.slug)

        if entry.mapping_status in ("website_primary", "transcript_reference_only"):
            plan.operations.append(
                SyncOperation(
                    SyncOpType.PROTECTED,
                    lesson_id=entry.slug,
                    reason=entry.mapping_status,
                )
            )
            continue

        src = entry.source_markdown_path(config)
        source_hash = sha256_file(src) if src and src.is_file() else None
        dest_path = entry.destination_mdx_path(root)
        published_hash = sha256_file(dest_path) if dest_path.is_file() else None
        prepared_hash = None
        if src and src.is_file():
            try:
                body, _ = _convert_entry_body(entry, src, config)
                prepared_hash = _body_sha(body)
            except Exception as exc:
                plan.operations.append(
                    SyncOperation(
                        SyncOpType.INVALID_REFERENCE,
                        lesson_id=entry.slug,
                        reason=f"conversion_error:{exc}",
                        blocking=True,
                    )
                )
                continue

        if entry.slug in invalid_by_lesson:
            plan.operations.append(
                SyncOperation(
                    SyncOpType.INVALID_REFERENCE,
                    lesson_id=entry.slug,
                    reason=f"invalid_refs:{len(invalid_by_lesson[entry.slug])}",
                    blocking=True,
                )
            )
            continue

        classification = rec.classification if rec else "unverified"

        recorded_src_early = rec.source_sha256 if rec else None
        src_changed_early = source_hash != recorded_src_early if recorded_src_early else True

        if entry.mapping_status == "new_candidate" or classification == CLASS_NEW_CANDIDATE:
            if entry.slug in registered_by_slug and dest_path.is_file():
                if (
                    not src_changed_early
                    and published_hash is not None
                    and published_hash == prepared_hash
                    and rec
                    and source_hash == rec.source_sha256
                ):
                    plan.operations.append(
                        SyncOperation(
                            SyncOpType.SKIP_UNCHANGED,
                            lesson_id=entry.slug,
                            reason="registered_lesson_unchanged",
                            source_sha256=source_hash,
                            published_sha256=published_hash,
                        )
                    )
                    continue
                if dest_path.is_file() and src and src.is_file():
                    plan.operations.append(
                        SyncOperation(
                            SyncOpType.UPDATE,
                            lesson_id=entry.slug,
                            destination_mdx=entry.raw["destination_mdx"],
                            source_sha256=source_hash,
                            prepared_sha256=prepared_hash,
                            published_sha256=published_hash,
                            reason="registered_lesson_update",
                        )
                    )
                    continue
            if not invalid_by_lesson.get(entry.slug):
                plan.operations.append(
                    SyncOperation(
                        SyncOpType.CREATE,
                        lesson_id=entry.slug,
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=source_hash,
                        prepared_sha256=prepared_hash,
                        reason="new_lesson_candidate",
                    )
                )
            continue

        if classification in (CLASS_WEBSITE_MANAGED, CLASS_TRANSCRIPT_ONLY):
            plan.operations.append(
                SyncOperation(
                    SyncOpType.PROTECTED,
                    lesson_id=entry.slug,
                    reason=classification,
                    source_sha256=source_hash,
                    published_sha256=published_hash,
                )
            )
            continue

        if classification in (CLASS_EMPTY_SOURCE, CLASS_PARTIAL_SOURCE):
            adopt_res = resolutions.get(entry.slug)
            # Incomplete sources adopt only via a resolution bound to both live hashes.
            strictly_bound = bool(
                adopt_res
                and adopt_res.source_sha256
                and adopt_res.destination_sha256
                and source_hash
                and published_hash
                and prepared_hash
            )
            if not (
                strictly_bound
                and resolution_allows_initial_adopt(
                    resolutions,
                    rec,
                    entry.slug,
                    source_sha256=source_hash,
                    destination_sha256=published_hash,
                )
            ):
                plan.operations.append(
                    SyncOperation(
                        SyncOpType.PROTECTED,
                        lesson_id=entry.slug,
                        reason="preserve published content (incomplete source)",
                        source_sha256=source_hash,
                        published_sha256=published_hash,
                    )
                )
                continue
            classification = CLASS_DIVERGENT_PROTECTED

        if not src or not src.is_file():
            plan.operations.append(
                SyncOperation(
                    SyncOpType.MISSING_SOURCE,
                    lesson_id=entry.slug,
                    blocking=True,
                    reason="source markdown missing",
                )
            )
            continue

        recorded_src = rec.source_sha256 if rec else None
        recorded_pub = rec.published_mdx_sha256 if rec else None

        dest_changed = _destination_drifts(published_hash, recorded_pub)
        src_changed = _source_drifts(source_hash, recorded_src)
        effective_class = classification
        if rec and rec.adoption_resolution_digest and classification == CLASS_DIVERGENT_PROTECTED:
            effective_class = CLASS_SOURCE_MANAGED

        if effective_class == CLASS_DIVERGENT_PROTECTED and not resolution_allows_initial_adopt(
            resolutions,
            rec,
            entry.slug,
            source_sha256=source_hash,
            destination_sha256=published_hash,
        ):
            plan.operations.append(
                SyncOperation(
                    SyncOpType.PROTECTED,
                    lesson_id=entry.slug,
                    reason="divergent_protected",
                    source_sha256=source_hash,
                    published_sha256=published_hash,
                    recorded_published_sha256=recorded_pub,
                )
            )
            if dest_changed and src_changed:
                plan.operations.append(
                    SyncOperation(
                        SyncOpType.CONFLICT,
                        lesson_id=entry.slug,
                        reason="both source and destination changed since baseline",
                        blocking=True,
                    )
                )
            elif dest_changed and not src_changed:
                plan.operations.append(
                    SyncOperation(
                        SyncOpType.CONFLICT,
                        lesson_id=entry.slug,
                        reason="destination modified on website",
                        blocking=True,
                        published_sha256=published_hash,
                        recorded_published_sha256=recorded_pub,
                    )
                )
            continue

        if not dest_path.is_file():
            plan.operations.append(
                SyncOperation(
                    SyncOpType.CREATE,
                    lesson_id=entry.slug,
                    destination_mdx=entry.raw["destination_mdx"],
                    source_markdown=entry.raw.get("source_markdown", ""),
                    source_sha256=source_hash,
                    prepared_sha256=prepared_hash,
                    reason="missing destination",
                )
            )
            continue

        pending_initial_adopt = effective_class == CLASS_DIVERGENT_PROTECTED and resolution_allows_initial_adopt(
            resolutions,
            rec,
            entry.slug,
            source_sha256=source_hash,
            destination_sha256=published_hash,
        )
        manifest = plan.asset_manifest
        asset_conflicts = asset_blocking_conflicts(
            manifest,
            entry.slug,
            rec=rec,
            source_markdown_unchanged=not src_changed,
        )
        if asset_conflicts and not src_changed:
            plan.operations.append(
                SyncOperation(
                    SyncOpType.CONFLICT,
                    lesson_id=entry.slug,
                    reason=";".join(asset_conflicts),
                    blocking=True,
                    source_sha256=source_hash,
                    published_sha256=published_hash,
                )
            )
            continue

        assets_apply = assets_need_file_apply(manifest, entry.slug)
        assets_init = assets_need_fingerprint_init(manifest, entry.slug, rec)
        assets_ok = assets_aligned_for_skip(manifest, entry.slug, rec)

        if (
            not pending_initial_adopt
            and not src_changed
            and not dest_changed
            and _lesson_matches_sync_state(
                rec,
                source_hash=source_hash,
                published_hash=published_hash,
                prepared_hash=prepared_hash,
            )
            and assets_ok
            and not assets_init
        ):
            plan.operations.append(
                SyncOperation(
                    SyncOpType.SKIP_UNCHANGED,
                    lesson_id=entry.slug,
                    reason="unchanged",
                    source_sha256=source_hash,
                    published_sha256=published_hash,
                )
            )
            continue

        if dest_changed and not src_changed:
            plan.operations.append(
                SyncOperation(
                    SyncOpType.CONFLICT,
                    lesson_id=entry.slug,
                    reason="destination modified on website",
                    blocking=True,
                    published_sha256=published_hash,
                    recorded_published_sha256=recorded_pub,
                )
            )
            continue

        initial_adopt = pending_initial_adopt
        source_managed = effective_class in SOURCE_MANAGED_CLASSIFICATIONS or effective_class == CLASS_SOURCE_MANAGED

        if initial_adopt or source_managed:
            if initial_adopt:
                update_reason = "initial_adopt_source"
            elif src_changed:
                update_reason = "source changed"
            elif assets_apply:
                update_reason = "assets changed"
            elif assets_init:
                update_reason = "asset_fingerprint_init"
            else:
                update_reason = "state_alignment"
            plan.operations.append(
                SyncOperation(
                    SyncOpType.UPDATE,
                    lesson_id=entry.slug,
                    destination_mdx=entry.raw["destination_mdx"],
                    source_sha256=source_hash,
                    prepared_sha256=prepared_hash,
                    published_sha256=published_hash,
                    reason=update_reason,
                )
            )
            continue

        plan.operations.append(
            SyncOperation(
                SyncOpType.REQUIRES_REVIEW,
                lesson_id=entry.slug,
                reason="not source-managed",
                blocking=True,
            )
        )

    from content_sync.shared_asset_reconciliation import collect_unresolved_shared_asset_issues

    active_lesson_ids = {
        o.lesson_id
        for o in plan.operations
        if o.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE)
    }
    shared_issues: list = []
    if active_lesson_ids:
        shared_issues = collect_unresolved_shared_asset_issues(
            plan.asset_manifest,
            resolutions,
            scope_lesson_ids=active_lesson_ids,
        )
    for issue in shared_issues:
        plan.operations.append(
            SyncOperation(
                SyncOpType.REQUIRES_REVIEW,
                lesson_id=issue.owner_lesson_id,
                reason=f"{issue.blocking_reason}:{issue.destination}",
                blocking=True,
            )
        )
    if shared_issues:
        plan.validation_publication_ready = False

    return plan