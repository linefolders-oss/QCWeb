"""Controlled synchronization apply with journal and rollback."""

from __future__ import annotations

import json
import os
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path

from content_sync.asset_sync import execute_manifest_to_staging
from content_sync.assets import copy_and_patch_html
from content_sync.config import get_source_config
from content_sync.discovery import run_discovery
from content_sync.discovery_manifest import DiscoveryEntryStatus
from content_sync.mapping import ContentMapEntry, load_content_map
from content_sync.content_registry import (
    infer_sidebar_order,
    registration_from_entry,
    register_published_lesson,
    restore_registry_snapshot,
    snapshot_registry,
    unregister_lesson,
)
from content_sync.mdx_compose import (
    default_frontmatter,
    default_module_index_frontmatter,
    preserve_frontmatter_replace_body,
)
from content_sync.migration_preview import _convert_entry_body
from content_sync.staging import assert_safe_staging_root, staging_layout
from content_sync.sync_baseline import (
    CLASS_DIVERGENT_PROTECTED,
    CLASS_EMPTY_SOURCE,
    CLASS_PARTIAL_SOURCE,
    CLASS_SOURCE_MANAGED,
)

_ADOPTABLE_PROTECTED = (CLASS_DIVERGENT_PROTECTED, CLASS_EMPTY_SOURCE, CLASS_PARTIAL_SOURCE)
from content_sync.sync_conflicts import load_resolutions, resolution_entry_digest
from content_sync.sync_fingerprints import converter_fingerprint, mapping_fingerprint
from content_sync.sync_planner import SyncOpType, SyncOperation, SyncPlan
from content_sync.sync_state import (
    LOCK_FILE,
    JOURNAL_FILE,
    LessonSyncRecord,
    SyncState,
    load_sync_state,
    save_sync_state,
)
from content_sync.asset_discovery import sha256_file
from content_sync.asset_manifest import AssetComparisonStatus
from content_sync.paths import resolve_sync_journal_path
from content_sync.write_guard import assert_safe_output_path, is_production_path

_BACKUP_DIR_NAME = ".sync_backups"


@dataclass
class SyncApplyResult:
    executed: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    files_written: int = 0
    state_updated: bool = False


class SyncApplyError(RuntimeError):
    pass


def _acquire_lock(lock_path: Path) -> None:
    if lock_path.exists():
        age = time.time() - lock_path.stat().st_mtime
        if age < 3600:
            raise SyncApplyError(f"Another sync may be running (lock: {lock_path})")
        lock_path.unlink(missing_ok=True)
    lock_path.write_text(str(os.getpid()), encoding="utf-8")


def _release_lock(lock_path: Path) -> None:
    lock_path.unlink(missing_ok=True)


def _journal_write(project_root: Path, entries: list[dict]) -> None:
    journal = resolve_sync_journal_path(project_root=project_root)
    journal.write_text(json.dumps({"entries": entries}, indent=2), encoding="utf-8")


def _ensure_module_index(
    docs_root: Path,
    entry: ContentMapEntry,
    *,
    module_title: str | None,
) -> Path | None:
    """Create index.mdx for a new module when missing (does not overwrite existing indexes)."""
    dest_mdx = entry.raw.get("destination_mdx", "")
    parts = Path(dest_mdx).parts
    if len(parts) < 2:
        return None
    module_dir = docs_root.joinpath(*parts[:-1])
    index_mdx = module_dir / "index.mdx"
    index_md = module_dir / "index.md"
    if index_mdx.is_file() or index_md.is_file():
        return None
    import re

    mod_num = entry.raw.get("module")
    if mod_num is None:
        m = re.match(r"module-(\d+)", parts[1])
        mod_num = int(m.group(1)) if m else 99
    title = module_title or parts[1].replace("-", " ").title()
    index_mdx.parent.mkdir(parents=True, exist_ok=True)
    index_mdx.write_text(
        default_module_index_frontmatter(title, int(mod_num)),
        encoding="utf-8",
    )
    return index_mdx


def apply_sync_plan(
    plan: SyncPlan,
    *,
    project_root: Path,
    apply: bool,
    state_path: Path | None = None,
    registry_path: Path | None = None,
) -> SyncApplyResult:
    """
    Apply CREATE/UPDATE operations. When apply=False, only counts planned writes.
    project_root may be an isolated test website root.
    """
    result = SyncApplyResult()
    if not apply:
        for op in plan.operations:
            if op.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE):
                result.executed.append(f"dry_run:{op.lesson_id}")
            elif op.op_type == SyncOpType.SKIP_UNCHANGED:
                result.skipped.append(op.lesson_id)
        return result

    if plan.blocking_count:
        raise SyncApplyError(f"Plan has {plan.blocking_count} blocking operations")

    config = get_source_config()
    state = load_sync_state(state_path)
    if state is None:
        raise SyncApplyError("sync state not initialized")
    state_backup = SyncState.from_dict(state.to_dict())
    resolutions = load_resolutions()

    lock_path = Path(__file__).with_name(".sync.lock")
    if project_root.resolve() == Path(__file__).resolve().parents[2]:
        _acquire_lock(lock_path)

    journal_entries: list[dict] = []
    registry_snapshot = snapshot_registry(registry_path)
    registered_slugs: list[str] = []
    lesson_state_touched = False
    shared_destinations_written: set[str] = set()
    backup_root = project_root / _BACKUP_DIR_NAME
    backup_root.mkdir(exist_ok=True)

    content_map = load_content_map().by_slug()

    def resolve_entry(lesson_id: str) -> ContentMapEntry | None:
        if lesson_id in content_map:
            return content_map[lesson_id]
        disc = run_discovery(get_source_config(), new_only=True)
        for me in disc.entries:
            if (me.lesson_id or me.slug) != lesson_id:
                continue
            if me.discovery_status != DiscoveryEntryStatus.NEW_CANDIDATE:
                return None
            lesson_dir = me.source_lesson_directory.replace("\\", "/")
            md_full = me.source_markdown.replace("\\", "/")
            rel_md = (
                md_full[len(lesson_dir) + 1 :]
                if md_full.startswith(lesson_dir + "/")
                else Path(md_full).name
            )
            return ContentMapEntry(
                raw={
                    "slug": lesson_id,
                    "conversion_profile": me.conversion_profile,
                    "source_directory": lesson_dir,
                    "source_markdown": rel_md,
                    "destination_mdx": me.destination_mdx,
                    "destination_assets": me.destination_assets,
                    "title": me.lesson_title or "",
                }
            )
        return None
    docs_root = project_root / "src" / "content" / "docs"
    public_root = project_root / "public"

    try:
        for op in plan.operations:
            if op.op_type not in (SyncOpType.CREATE, SyncOpType.UPDATE):
                if op.op_type == SyncOpType.SKIP_UNCHANGED:
                    result.skipped.append(op.lesson_id)
                continue

            entry = resolve_entry(op.lesson_id)
            if not entry:
                result.failed.append(op.lesson_id)
                continue

            src = entry.source_markdown_path(config)
            if not src or not src.is_file():
                raise SyncApplyError(f"Source missing during apply: {op.lesson_id}")

            current_src_hash = sha256_file(src)
            if op.source_sha256 and current_src_hash != op.source_sha256:
                raise SyncApplyError(f"Source changed after planning: {op.lesson_id}")

            dest_mdx = docs_root / entry.raw["destination_mdx"]
            if is_production_path(dest_mdx, project_root) or is_production_path(public_root, project_root):
                assert_safe_output_path(dest_mdx.relative_to(project_root))

            rec_early = state.lessons.get(op.lesson_id)
            asset_only_apply = (
                op.reason in ("assets changed", "asset_fingerprint_init")
                and rec_early is not None
                and current_src_hash == rec_early.source_sha256
                and dest_mdx.is_file()
            )
            body, _ = _convert_entry_body(entry, src, config)
            prior_classification = (
                rec_early.classification if rec_early is not None else None
            )
            adopt_res = resolutions.get(op.lesson_id)
            if (
                adopt_res
                and adopt_res.decision == "adopt_source"
                and prior_classification in _ADOPTABLE_PROTECTED
            ):
                if adopt_res.source_sha256 and current_src_hash != adopt_res.source_sha256:
                    raise SyncApplyError(
                        f"Stale adopt_source resolution (source hash): {op.lesson_id}"
                    )
                if dest_mdx.is_file():
                    live_dest = sha256_file(dest_mdx)
                    if (
                        adopt_res.destination_sha256
                        and live_dest != adopt_res.destination_sha256
                    ):
                        raise SyncApplyError(
                            f"Stale adopt_source resolution (destination hash): {op.lesson_id}"
                        )

            if dest_mdx.is_file():
                existing_mdx = dest_mdx.read_text(encoding="utf-8")
                new_mdx = preserve_frontmatter_replace_body(existing_mdx, body)
            else:
                title = entry.raw.get("title") or entry.slug.split("/")[-1]
                order = infer_sidebar_order(entry)
                new_mdx = default_frontmatter(title, sidebar_order=order) + body
                existing_mdx = ""
                idx = _ensure_module_index(
                    docs_root,
                    entry,
                    module_title=entry.raw.get("module_title"),
                )
                if idx is not None:
                    journal_entries.append(
                        {
                            "path": str(idx.relative_to(project_root)),
                            "created": True,
                        }
                    )

            dest_mdx.parent.mkdir(parents=True, exist_ok=True)
            wrote_mdx = False
            if asset_only_apply:
                pass
            elif dest_mdx.is_file() and new_mdx == existing_mdx:
                wrote_mdx = False
            else:
                tmp = dest_mdx.with_suffix(".mdx.sync_tmp")
                tmp.write_text(new_mdx, encoding="utf-8")

                from content_sync.mdx_compile_check import run_mdx_compile_check

                compile_ok, compile_detail = run_mdx_compile_check([tmp], strict=True)
                if not compile_ok:
                    tmp.unlink(missing_ok=True)
                    detail = compile_detail.get("stdout", "") or compile_detail.get("stderr", "")
                    raise SyncApplyError(
                        f"MDX/KaTeX compile check failed for {op.lesson_id}: {detail[:800]}"
                    )

                if dest_mdx.is_file():
                    backup = backup_root / entry.raw["destination_mdx"].replace("/", "__")
                    shutil.copy2(dest_mdx, backup)
                    journal_entries.append(
                        {"path": str(dest_mdx.relative_to(project_root)), "backup": str(backup)}
                    )
                else:
                    journal_entries.append(
                        {
                            "path": str(dest_mdx.relative_to(project_root)),
                            "created": True,
                        }
                    )

                shutil.move(str(tmp), str(dest_mdx))
                wrote_mdx = True
                result.files_written += 1
            result.executed.append(op.lesson_id)

            rec = state.lessons.get(op.lesson_id)

            # Assets for this lesson from manifest
            if plan.asset_manifest:
                lesson_asset_entries = [
                    ae
                    for ae in plan.asset_manifest.entries
                    if op.lesson_id
                    in (ae.owner_lesson_id, *ae.associated_lesson_ids)
                ]
                any_source_asset_change = False
                if rec:
                    for ae in lesson_asset_entries:
                        prev_src = rec.asset_source_hashes.get(ae.destination)
                        if (
                            prev_src
                            and ae.source_sha256
                            and prev_src != ae.source_sha256
                        ):
                            any_source_asset_change = True
                            break
                for ae in plan.asset_manifest.entries:
                    if op.lesson_id not in (
                        ae.owner_lesson_id,
                        *ae.associated_lesson_ids,
                    ):
                        continue
                    if ae.comparison_status == AssetComparisonStatus.IDENTICAL:
                        if rec and ae.prepared_sha256:
                            rec.asset_destinations[ae.destination] = ae.prepared_sha256
                            if ae.source_sha256:
                                rec.asset_source_hashes[ae.destination] = ae.source_sha256
                        continue
                    if ae.comparison_status in (
                        AssetComparisonStatus.CONFLICT,
                        AssetComparisonStatus.WEBSITE_MODIFIED,
                    ):
                        raise SyncApplyError(
                            f"Asset conflict or website-managed drift: {ae.destination}"
                        )
                    if (
                        ae.comparison_status == AssetComparisonStatus.PREPARED_DIFFERENCE
                        and rec
                    ):
                        prev_src = rec.asset_source_hashes.get(ae.destination)
                        if (
                            prev_src
                            and prev_src == ae.source_sha256
                            and op.source_sha256 == rec.source_sha256
                            and not any_source_asset_change
                        ):
                            raise SyncApplyError(
                                f"Destination asset modified without source change: {ae.destination}"
                            )
                        if (
                            any_source_asset_change
                            and prev_src
                            and prev_src == ae.source_sha256
                        ):
                            continue
                    if ae.shared.value in ("shared", "module_shared"):
                        from content_sync.shared_asset_reconciliation import (
                            resolution_allows_prepared_asset_reconcile,
                        )

                        if not resolution_allows_prepared_asset_reconcile(resolutions, ae):
                            raise SyncApplyError(
                                f"Refusing to overwrite shared asset without review: {ae.destination}"
                            )
                        if ae.destination in shared_destinations_written:
                            if rec and ae.prepared_sha256:
                                rec.asset_destinations[ae.destination] = ae.prepared_sha256
                                if ae.source_sha256:
                                    rec.asset_source_hashes[ae.destination] = ae.source_sha256
                            continue
                    src_asset = config.source.root / ae.source
                    dest_asset = public_root / ae.destination
                    dest_asset.parent.mkdir(parents=True, exist_ok=True)
                    if dest_asset.is_file():
                        bkp = backup_root / ae.destination.replace("/", "__")
                        shutil.copy2(dest_asset, bkp)
                        journal_entries.append(
                            {"path": f"public/{ae.destination}", "backup": str(bkp)}
                        )
                    if ae.asset_type.value == "html":
                        copy_and_patch_html(src_asset, dest_asset)
                    else:
                        shutil.copy2(src_asset, dest_asset)
                    result.files_written += 1
                    if rec and ae.prepared_sha256:
                        rec.asset_destinations[ae.destination] = ae.prepared_sha256
                        if ae.source_sha256:
                            rec.asset_source_hashes[ae.destination] = ae.source_sha256
                    if ae.shared.value in ("shared", "module_shared"):
                        shared_destinations_written.add(ae.destination)

            published_hash = sha256_file(dest_mdx) if dest_mdx.is_file() else None
            if rec:
                rec.source_sha256 = current_src_hash
                rec.published_mdx_sha256 = published_hash
                rec.prepared_body_sha256 = op.prepared_sha256
                rec.sync_status = "published"
                if (
                    adopt_res
                    and adopt_res.decision == "adopt_source"
                    and prior_classification in _ADOPTABLE_PROTECTED
                ):
                    rec.classification = CLASS_SOURCE_MANAGED
                    rec.adoption_resolution_digest = resolution_entry_digest(adopt_res)
                lesson_state_touched = True
            elif op.op_type == SyncOpType.CREATE:
                state.lessons[op.lesson_id] = LessonSyncRecord(
                    lesson_id=op.lesson_id,
                    classification="registered_new",
                    destination_mdx=entry.raw["destination_mdx"],
                    source_sha256=current_src_hash,
                    published_mdx_sha256=published_hash,
                    prepared_body_sha256=op.prepared_sha256,
                    sync_status="published",
                )
                lesson_state_touched = True

            if op.op_type == SyncOpType.CREATE:
                reg = registration_from_entry(
                    entry,
                    sidebar_order=infer_sidebar_order(entry),
                    module_title=entry.raw.get("module_title"),
                )
                register_published_lesson(reg, registry_path=registry_path)
                registered_slugs.append(op.lesson_id)

        if journal_entries:
            _journal_write(project_root, journal_entries)

        fp_needs_refresh = (
            state.converter_fingerprint != converter_fingerprint()
            or state.mapping_fingerprint != mapping_fingerprint()
        )
        if result.files_written > 0 or lesson_state_touched or fp_needs_refresh:
            state.converter_fingerprint = converter_fingerprint()
            state.mapping_fingerprint = mapping_fingerprint()
            save_sync_state(state, state_path)
            result.state_updated = True
    except Exception:
        rollback_from_journal(project_root, journal_entries, backup_root)
        restore_registry_snapshot(registry_snapshot, registry_path)
        save_sync_state(state_backup, state_path)
        raise
    finally:
        if project_root.resolve() == Path(__file__).resolve().parents[2]:
            _release_lock(lock_path)

    return result


def rollback_from_journal(
    project_root: Path,
    journal_entries: list[dict],
    backup_root: Path,
) -> None:
    for entry in reversed(journal_entries):
        rel = entry.get("path", "")
        if not rel:
            continue
        target = project_root / rel
        if entry.get("created"):
            target.unlink(missing_ok=True)
            continue
        backup = Path(entry.get("backup", ""))
        if not backup.is_file():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(backup, target)