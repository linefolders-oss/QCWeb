"""Explicit hash-bound reconciliation for shared / module-shared assets."""

from __future__ import annotations

from dataclasses import dataclass

from content_sync.asset_manifest import AssetComparisonStatus, AssetManifest, AssetManifestEntry, SharedAssetStatus
from content_sync.plan_approval_assets import planned_asset_operation
from content_sync.sync_conflicts import ConflictResolution

DECISION_RECONCILE_PREPARED_ASSET = "reconcile_prepared_asset"


def asset_requires_file_write(entry: AssetManifestEntry) -> bool:
    return planned_asset_operation(entry) in ("update", "create")


def is_shared_scope(entry: AssetManifestEntry) -> bool:
    return entry.shared in (SharedAssetStatus.SHARED, SharedAssetStatus.MODULE_SHARED)


def resolution_allows_prepared_asset_reconcile(
    resolutions: dict[str, ConflictResolution],
    entry: AssetManifestEntry,
) -> bool:
    if not is_shared_scope(entry):
        return True
    if not asset_requires_file_write(entry):
        return True
    res = resolutions.get(entry.destination)
    if not res or res.decision != DECISION_RECONCILE_PREPARED_ASSET:
        return False
    if res.asset_destination and res.asset_destination != entry.destination:
        return False
    if res.source_sha256 and entry.source_sha256 and res.source_sha256 != entry.source_sha256:
        return False
    if res.prepared_sha256 and entry.prepared_sha256 and res.prepared_sha256 != entry.prepared_sha256:
        return False
    if res.destination_sha256 and entry.destination_sha256 and res.destination_sha256 != entry.destination_sha256:
        return False
    return True


@dataclass
class SharedAssetPlanIssue:
    destination: str
    owner_lesson_id: str
    referencing_lessons: list[str]
    shared: str
    planned_operation: str
    blocking_reason: str
    source_sha256: str | None
    prepared_sha256: str | None
    destination_sha256: str | None


def collect_unresolved_shared_asset_issues(
    manifest: AssetManifest | None,
    resolutions: dict[str, ConflictResolution],
    *,
    scope_lesson_ids: set[str] | None = None,
) -> list[SharedAssetPlanIssue]:
    if manifest is None:
        return []
    seen: set[str] = set()
    issues: list[SharedAssetPlanIssue] = []
    for entry in manifest.entries:
        if entry.destination in seen:
            continue
        if scope_lesson_ids is not None:
            if not scope_lesson_ids:
                continue
            owners = {entry.owner_lesson_id, *entry.associated_lesson_ids}
            if not owners.intersection(scope_lesson_ids):
                continue
        if not is_shared_scope(entry):
            continue
        if not asset_requires_file_write(entry):
            continue
        if resolution_allows_prepared_asset_reconcile(resolutions, entry):
            seen.add(entry.destination)
            continue
        seen.add(entry.destination)
        refs = sorted({entry.owner_lesson_id, *entry.associated_lesson_ids})
        issues.append(
            SharedAssetPlanIssue(
                destination=entry.destination,
                owner_lesson_id=entry.owner_lesson_id,
                referencing_lessons=refs,
                shared=entry.shared.value,
                planned_operation=planned_asset_operation(entry),
                blocking_reason="shared_asset_requires_explicit_resolution",
                source_sha256=entry.source_sha256,
                prepared_sha256=entry.prepared_sha256,
                destination_sha256=entry.destination_sha256 if entry.destination_exists else None,
            )
        )
    return issues