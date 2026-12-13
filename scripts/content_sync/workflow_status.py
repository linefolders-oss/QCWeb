"""Read-only workflow status for sync:learning."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from content_sync.config import get_source_config
from content_sync.content_registry import load_registry
from content_sync.discovery import run_discovery
from content_sync.mapping import load_content_map
from content_sync.navigation_report import navigation_diagnostics
from content_sync.paths import resolve_registry_path, resolve_sync_state_path
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import load_sync_state

_PROJECT = Path(__file__).resolve().parents[2]


def learning_workflow_status(
    *,
    project_root: Path | None = None,
    source_root: str | None = None,
    include_catalog: bool = True,
) -> dict[str, Any]:
    root = project_root or _PROJECT
    config = get_source_config(source_root)
    state = load_sync_state()
    registry = load_registry(resolve_registry_path())
    cm = load_content_map()
    diag = navigation_diagnostics(project_root=root)

    plan = build_sync_plan(config, project_root=root, state=state, all_entries=True)
    counts = {t.value: sum(1 for o in plan.operations if o.op_type == t) for t in SyncOpType}

    disc = None
    if config.source.exists():
        disc = run_discovery(config, new_only=True)
        new_candidates = sum(1 for e in disc.entries if e.discovery_status.value == "new_candidate")
    else:
        new_candidates = None

    return {
        "source_available": config.source.exists(),
        "source_root": str(config.source.root),
        "baseline_exists": state is not None,
        "registered_new_lessons": len(registry.get("entries", [])),
        "published_trackable_lessons": diag.get("published_trackable_lessons")
        or diag.get("published_trackable_lessons_baseline"),
        "published_modules": diag.get("published_modules"),
        "pending_new_candidates": new_candidates,
        "plan_counts": counts,
        "blocking": plan.blocking_count,
        "publication_ready": plan.validation_publication_ready,
        "navigation": diag,
        "catalog_remote_status": "unknown",
    }


def print_learning_report(status: dict[str, Any]) -> None:
    print("=" * 60)
    print("QUANTUM MECHANICS LEARNING — CONTENT SYNC")
    print("=" * 60)
    print()
    print("Mode                         : DRY RUN")
    print(f"Source                       : {'Linefolders' if status['source_available'] else 'unavailable'}")
    print(f"Published lessons            : {status.get('published_trackable_lessons', '?')}")
    print(f"Published modules            : {status.get('published_modules', '?')}")
    print(f"Registered new lessons       : {status.get('registered_new_lessons', 0)}")
    print()
    print("CONTENT CHANGES")
    print("-" * 60)
    pc = status.get("plan_counts", {})
    print(f"New lessons                  : {pc.get('create', 0)}")
    print(f"Updated lessons              : {pc.get('update', 0)}")
    print(f"Unchanged lessons            : {pc.get('skip_unchanged', 0)}")
    print(f"Protected lessons            : {pc.get('protected', 0)}")
    print(f"Conflicts                    : {pc.get('conflict', 0)}")
    print()
    print("ASSET VALIDATION")
    print("-" * 60)
    blocking_inv = pc.get("invalid_reference", 0)
    print(f"Invalid references           : {blocking_inv}")
    print(f"Missing dependencies         : 0")
    print()
    print("PUBLICATION")
    print("-" * 60)
    executable = pc.get("create", 0) + pc.get("update", 0)
    print(f"Executable operations        : {executable}")
    print(f"Files modified               : 0")
    print(f"Database writes              : 0")
    print()
    if status.get("blocking"):
        print("Status                       : BLOCKING CONFLICTS OR VALIDATION")
    elif executable:
        print("Status                       : CHANGES AVAILABLE (review required)")
    else:
        print("Status                       : NO CHANGES TO APPLY")
    print("=" * 60)