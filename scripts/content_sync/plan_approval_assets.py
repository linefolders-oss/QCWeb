"""Deterministic asset operations digest for approved-plan fingerprints."""

from __future__ import annotations

from typing import Any

from content_sync.asset_manifest import AssetComparisonStatus, AssetManifest, AssetManifestEntry
from content_sync.sync_planner import SyncOpType, SyncPlan


def planned_asset_operation(entry: AssetManifestEntry) -> str:
    status = entry.comparison_status
    if status == AssetComparisonStatus.IDENTICAL:
        return "skip"
    if status == AssetComparisonStatus.NEW_ASSET:
        return "create"
    if status in (
        AssetComparisonStatus.PREPARED_DIFFERENCE,
        AssetComparisonStatus.MISSING_DESTINATION,
    ):
        return "update"
    if status in (AssetComparisonStatus.CONFLICT, AssetComparisonStatus.WEBSITE_MODIFIED):
        return "conflict"
    if status == AssetComparisonStatus.MISSING_SOURCE:
        return "missing_source"
    if status in (AssetComparisonStatus.EXCLUDED, AssetComparisonStatus.WEBSITE_MANAGED):
        return "exclude"
    if status == AssetComparisonStatus.SHARED_ASSET:
        return "shared_review"
    return "review"


def _dependency_digest(entry: AssetManifestEntry) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for dep in entry.dependencies:
        if isinstance(dep, dict):
            path = dep.get("path", "")
            sha = dep.get("sha256", "")
        else:
            path = str(dep)
            sha = ""
        if path:
            out.append({"path": path, "sha256": sha})
    return sorted(out, key=lambda d: d["path"])


def asset_entry_digest(entry: AssetManifestEntry) -> dict[str, Any]:
    return {
        "source": entry.source,
        "destination": entry.destination,
        "asset_type": entry.asset_type.value,
        "planned_operation": planned_asset_operation(entry),
        "source_sha256": entry.source_sha256,
        "prepared_sha256": entry.prepared_sha256,
        "destination_sha256": entry.destination_sha256 if entry.destination_exists else None,
        "destination_absent": not entry.destination_exists,
        "dependency_hashes": _dependency_digest(entry),
        "shared": entry.shared.value,
    }


def scoped_lesson_ids(plan: SyncPlan) -> set[str]:
    ids = set(plan.scope_lesson_ids)
    for op in plan.operations:
        if op.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE):
            ids.add(op.lesson_id)
    return ids


def executable_assets_digest(plan: SyncPlan) -> list[dict[str, Any]]:
    manifest: AssetManifest | None = plan.asset_manifest  # type: ignore[assignment]
    if manifest is None:
        return []
    lesson_ids = scoped_lesson_ids(plan)
    rows: list[dict[str, Any]] = []
    for entry in manifest.entries:
        if lesson_ids:
            owners = {entry.owner_lesson_id, *entry.associated_lesson_ids}
            if not owners.intersection(lesson_ids):
                continue
        rows.append(asset_entry_digest(entry))
    rows.sort(key=lambda r: (r["destination"], r["source"]))
    return rows