"""Deterministic approved-plan fingerprints for content synchronization."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from content_sync.config import ContentSourceConfig
from content_sync.content_registry import load_registry, snapshot_registry
from content_sync.paths import resolve_registry_path, resolve_sync_state_path
from content_sync.sync_fingerprints import converter_fingerprint, mapping_fingerprint
from content_sync.plan_approval_assets import executable_assets_digest
from content_sync.sync_conflicts import load_resolutions, resolution_entry_digest
from content_sync.sync_planner import SyncOpType, SyncPlan
from content_sync.sync_state import SyncState, load_sync_state

PLAN_SCHEMA = "qm-content-approved-plan"
PLAN_VERSION = 2


class PlanApprovalError(RuntimeError):
    pass


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _resolutions_digest() -> str:
    resolutions = load_resolutions()
    digests = sorted(resolution_entry_digest(r) for r in resolutions.values())
    return _sha256_text(json.dumps(digests, sort_keys=True))


def _operation_digest(plan: SyncPlan) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for op in plan.operations:
        if op.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE):
            out.append(
                {
                    "op": op.op_type.value,
                    "lesson_id": op.lesson_id,
                    "destination_mdx": op.destination_mdx,
                    "prepared_sha256": op.prepared_sha256,
                    "source_sha256": op.source_sha256,
                    "published_sha256": op.published_sha256,
                }
            )
    return sorted(out, key=lambda x: x["lesson_id"])


def build_content_plan_snapshot(
    *,
    plan: SyncPlan,
    state: SyncState | None,
    config: ContentSourceConfig,
    project_root: Path,
    scope: dict[str, Any],
) -> dict[str, Any]:
    registry_path = resolve_registry_path()
    state_path = resolve_sync_state_path()
    return {
        "schema": PLAN_SCHEMA,
        "version": PLAN_VERSION,
        "project_root": str(project_root.resolve()),
        "source_root": str(config.source.root.resolve()),
        "scope": scope,
        "converter_fingerprint": converter_fingerprint(),
        "mapping_fingerprint": mapping_fingerprint(),
        "state_path": str(state_path.resolve()),
        "registry_path": str(registry_path.resolve()),
        "state_digest": _sha256_text(json.dumps(state.to_dict() if state else {}, sort_keys=True)),
        "registry_digest": snapshot_registry(registry_path),
        "resolutions_digest": _resolutions_digest(),
        "blocking": plan.blocking_count,
        "publication_ready": plan.validation_publication_ready,
        "executable_operations": _operation_digest(plan),
        "executable_assets": executable_assets_digest(plan),
        "operation_counts": {
            t.value: sum(1 for o in plan.operations if o.op_type == t) for t in SyncOpType
        },
    }


def fingerprint_snapshot(snapshot: dict[str, Any]) -> str:
    payload = {k: v for k, v in snapshot.items() if k not in ("fingerprint", "human_summary")}
    return _sha256_text(json.dumps(payload, sort_keys=True))


def assert_safe_plan_path(path: Path, project_root: Path) -> None:
    resolved = path.resolve()
    docs = project_root / "src" / "content" / "docs"
    public = project_root / "public"
    for forbidden in (docs, public):
        if resolved == forbidden or str(resolved).startswith(str(forbidden.resolve()) + "\\") or str(
            resolved
        ).startswith(str(forbidden.resolve()) + "/"):
            raise PlanApprovalError(f"Plan path cannot be inside production content: {resolved}")
    if resolved.suffix.lower() not in (".json",):
        raise PlanApprovalError("Approved plan must use a .json file path")


def save_approved_plan(path: Path, snapshot: dict[str, Any], *, human_summary: dict[str, Any] | None = None) -> None:
    fp = fingerprint_snapshot(snapshot)
    doc = {
        **snapshot,
        "fingerprint": fp,
        "human_summary": human_summary or {},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def load_approved_plan(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise PlanApprovalError(f"Approved plan not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != PLAN_SCHEMA:
        raise PlanApprovalError(f"Unsupported plan schema: {data.get('schema')}")
    version = data.get("version", 1)
    if version not in (1, PLAN_VERSION):
        raise PlanApprovalError(f"Unsupported plan version: {version}")
    stored = data.get("fingerprint")
    recomputed = fingerprint_snapshot(data)
    if stored != recomputed:
        raise PlanApprovalError("Approved plan file is corrupt (fingerprint mismatch)")
    return data


def verify_approved_plan(path: Path, current: dict[str, Any]) -> None:
    approved = load_approved_plan(path)
    current_fp = fingerprint_snapshot(current)
    if approved.get("fingerprint") != current_fp:
        raise PlanApprovalError(
            "Stale approved plan: source, destination, state, registry, or planned operations changed since review. "
            "Re-run with --dry-run --save-plan and review again."
        )
    if approved.get("blocking"):
        raise PlanApprovalError("Approved plan contains blocking operations")
    if not approved.get("publication_ready"):
        raise PlanApprovalError("Approved plan is not publication_ready")


def require_approved_plan_for_apply(
    *,
    apply: bool,
    project_root: Path,
    production_root: Path,
    approved_plan_path: Path | None,
    current_snapshot: dict[str, Any],
) -> None:
    if not apply:
        return
    is_production = project_root.resolve() == production_root.resolve()
    if not is_production and approved_plan_path is None:
        return
    if approved_plan_path is None:
        raise PlanApprovalError(
            "Production apply requires --approved-plan <path> from a recent --dry-run --save-plan"
        )
    assert_safe_plan_path(approved_plan_path, project_root)
    verify_approved_plan(approved_plan_path, current_snapshot)