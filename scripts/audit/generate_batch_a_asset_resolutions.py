#!/usr/bin/env python3
"""Generate proposed hash-bound asset resolutions for Batch A HTML drift."""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_sync import build_asset_manifest
from content_sync.config import get_source_config
from content_sync.plan_approval_assets import planned_asset_operation
from content_sync.shared_asset_reconciliation import DECISION_RECONCILE_PREPARED_ASSET, is_shared_scope

_AUDIT = _ROOT / "docs" / "audit"
_HTML = _AUDIT / "batch-a-html-prealign-analysis.json"
_PROPOSED_LESSONS = _AUDIT / "proposed-batch-a-adoption-resolutions.json"
_OUT = _AUDIT / "proposed-batch-a-asset-resolutions.json"


def main() -> int:
    proposed = json.loads(_PROPOSED_LESSONS.read_text(encoding="utf-8"))
    lesson_ids = [r["lesson_id"] for r in proposed["resolutions"]]
    html_rows = {r["destination_relative"]: r for r in json.loads(_HTML.read_text())["files"]}

    cfg = get_source_config()
    full = build_asset_manifest(cfg, project_root=_ROOT, all_entries=True)
    batch_dests: set[str] = set()
    for slug in lesson_ids:
        for e in build_asset_manifest(cfg, project_root=_ROOT, lesson=slug).entries:
            if planned_asset_operation(e) in ("update", "create"):
                batch_dests.add(e.destination)
    by_dest = {e.destination: e for e in full.entries if e.destination in batch_dests}

    resolutions = []
    owned_workflow = []
    for dest, entry in sorted(by_dest.items()):
        op = planned_asset_operation(entry)
        html = html_rows.get(dest, {})
        row = {
            "asset_destination": dest,
            "source_path": str(cfg.source.root / entry.source),
            "source_relative": entry.source,
            "source_sha256": entry.source_sha256,
            "prepared_sha256": entry.prepared_sha256,
            "destination_sha256": entry.destination_sha256,
            "shared": entry.shared.value,
            "owner_lesson_id": entry.owner_lesson_id,
            "referencing_lesson_ids": sorted({entry.owner_lesson_id, *entry.associated_lesson_ids}),
            "planned_operation": op,
            "difference_classification": html.get("difference_classification", []),
            "educational_risk": html.get("website_functionality_risk", False),
        }
        needs_explicit = (
            is_shared_scope(entry)
            and op in ("update", "create")
            and entry.comparison_status.value != "identical"
        )
        if needs_explicit:
            resolutions.append(
                {
                    "lesson_id": entry.owner_lesson_id,
                    "asset_destination": dest,
                    "decision": DECISION_RECONCILE_PREPARED_ASSET,
                    "source_sha256": entry.source_sha256,
                    "prepared_sha256": entry.prepared_sha256,
                    "destination_sha256": entry.destination_sha256,
                    "shared": entry.shared.value,
                    "referencing_lesson_ids": row["referencing_lesson_ids"],
                    "planned_operation": op,
                    "review_justification": (
                        "LF-prepared HTML embed/navigation normalization; "
                        f"classifications={html.get('difference_classification', [])}"
                    ),
                    "proposed_not_active": True,
                }
            )
        elif op in ("update", "create"):
            owned_workflow.append(row)

    dup_note = Counter()
    total_digest_rows = 0
    for slug in lesson_ids:
        for e in build_asset_manifest(cfg, project_root=_ROOT, lesson=slug).entries:
            if planned_asset_operation(e) in ("update", "create"):
                total_digest_rows += 1
                dup_note[e.destination] += 1

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "proposed_not_active": True,
        "explicit_shared_resolution_count": len(resolutions),
        "owned_asset_workflow_count": len(owned_workflow),
        "unique_html_prepared_difference": len(html_rows),
        "apply_bound_manifest_rows": total_digest_rows,
        "duplicate_destination_apply_rows": {
            k: v for k, v in dup_note.items() if v > 1
        },
        "non_html_apply_bound_note": "Remaining apply-bound rows are fingerprint init or duplicate per-lesson manifest scans.",
        "resolutions": resolutions,
        "owned_workflow_assets": owned_workflow,
    }
    _OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {_OUT} shared={len(resolutions)} owned={len(owned_workflow)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())