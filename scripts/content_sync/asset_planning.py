"""Asset-side planning helpers for incremental synchronization."""

from __future__ import annotations

from content_sync.asset_manifest import (
    AssetComparisonStatus,
    AssetManifest,
    AssetManifestEntry,
    SharedAssetStatus,
)
from content_sync.sync_state import LessonSyncRecord


def manifest_entries_for_lesson(manifest: AssetManifest | None, lesson_id: str) -> list[AssetManifestEntry]:
    if manifest is None:
        return []
    return [
        e
        for e in manifest.entries
        if lesson_id in (e.owner_lesson_id, *e.associated_lesson_ids)
    ]


def asset_blocking_conflicts(
    manifest: AssetManifest | None,
    lesson_id: str,
    *,
    rec: LessonSyncRecord | None,
    source_markdown_unchanged: bool,
) -> list[str]:
    issues: list[str] = []
    entries = manifest_entries_for_lesson(manifest, lesson_id)
    any_source_asset_change = False
    if rec:
        for entry in entries:
            prev_src = rec.asset_source_hashes.get(entry.destination)
            if prev_src and entry.source_sha256 and prev_src != entry.source_sha256:
                any_source_asset_change = True
                break
    if any_source_asset_change:
        return issues
    for entry in entries:
        if entry.comparison_status == AssetComparisonStatus.CONFLICT:
            issues.append(f"asset_conflict:{entry.destination}")
        if entry.comparison_status == AssetComparisonStatus.WEBSITE_MODIFIED:
            issues.append(f"website_modified:{entry.destination}")
        if source_markdown_unchanged and rec:
            prev_src = rec.asset_source_hashes.get(entry.destination)
            source_asset_unchanged = bool(
                prev_src and entry.source_sha256 and prev_src == entry.source_sha256
            )
            recorded_prep = rec.asset_destinations.get(entry.destination)
            if (
                source_asset_unchanged
                and entry.comparison_status == AssetComparisonStatus.PREPARED_DIFFERENCE
                and recorded_prep
                and entry.prepared_sha256
                and recorded_prep == entry.prepared_sha256
                and entry.destination_sha256 != entry.prepared_sha256
            ):
                issues.append(f"destination_asset_modified:{entry.destination}")
            if (
                source_asset_unchanged
                and entry.comparison_status == AssetComparisonStatus.WEBSITE_MODIFIED
            ):
                issues.append(f"destination_asset_modified:{entry.destination}")
            if (
                source_asset_unchanged
                and entry.comparison_status == AssetComparisonStatus.IDENTICAL
                and recorded_prep
                and entry.destination_sha256
                and recorded_prep != entry.destination_sha256
            ):
                issues.append(f"destination_asset_modified:{entry.destination}")
            elif (
                source_asset_unchanged
                and recorded_prep
                and entry.destination_sha256
                and recorded_prep != entry.destination_sha256
            ):
                issues.append(f"destination_asset_modified:{entry.destination}")
        if entry.shared in (SharedAssetStatus.SHARED, SharedAssetStatus.MODULE_SHARED):
            if entry.comparison_status in (
                AssetComparisonStatus.CONFLICT,
                AssetComparisonStatus.WEBSITE_MODIFIED,
            ):
                issues.append(f"shared_asset_conflict:{entry.destination}")
    return issues


def assets_need_file_apply(manifest: AssetManifest | None, lesson_id: str) -> bool:
    for entry in manifest_entries_for_lesson(manifest, lesson_id):
        if entry.comparison_status in (
            AssetComparisonStatus.NEW_ASSET,
            AssetComparisonStatus.PREPARED_DIFFERENCE,
            AssetComparisonStatus.MISSING_DESTINATION,
        ):
            return True
    return False


def assets_need_fingerprint_init(
    manifest: AssetManifest | None,
    lesson_id: str,
    rec: LessonSyncRecord | None,
) -> bool:
    if not rec:
        return False
    for entry in manifest_entries_for_lesson(manifest, lesson_id):
        if entry.comparison_status != AssetComparisonStatus.IDENTICAL:
            continue
        if entry.destination not in rec.asset_destinations:
            return True
    return False


def assets_aligned_for_skip(
    manifest: AssetManifest | None,
    lesson_id: str,
    rec: LessonSyncRecord | None,
) -> bool:
    entries = manifest_entries_for_lesson(manifest, lesson_id)
    if not entries:
        return True
    for entry in entries:
        if entry.comparison_status != AssetComparisonStatus.IDENTICAL:
            return False
        if rec:
            recorded = rec.asset_destinations.get(entry.destination)
            if recorded and recorded != entry.prepared_sha256:
                return False
    return True