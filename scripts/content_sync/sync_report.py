"""Synchronization and reference-resolution reporting."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from content_sync.sync_planner import SyncPlan, SyncOpType


@dataclass
class ReferenceIssueResolution:
    lesson_id: str
    issue_type: str
    original_reference: str = ""
    generated_reference: str = ""
    expected_destination: str = ""
    root_cause: str = ""
    resolution: str = ""
    status: str = "resolved"

    def to_dict(self) -> dict:
        return {
            "lesson_id": self.lesson_id,
            "issue_type": self.issue_type,
            "original_reference": self.original_reference,
            "generated_reference": self.generated_reference,
            "expected_destination": self.expected_destination,
            "root_cause": self.root_cause,
            "resolution": self.resolution,
            "status": self.status,
        }


PHASE5_REFERENCE_FIXES: list[ReferenceIssueResolution] = [
    ReferenceIssueResolution(
        lesson_id="(21 lessons, module 04)",
        issue_type="missing_asset",
        original_reference="../assets/<demo>.html",
        generated_reference="/quantum-mechanics/module-04-.../assets/assets/<demo>.html",
        expected_destination="/quantum-mechanics/module-04-.../assets/<demo>.html",
        root_cause="public_url_root already ends with /assets; iframe path still prefixed assets/",
        resolution="qm_converter.public_url_for_embed_path() strips duplicate assets segment",
        status="resolved",
    ),
    ReferenceIssueResolution(
        lesson_id="(10 essence lessons)",
        issue_type="workspace_absolute_path",
        original_reference="TeX: T:\\mathbb, \\longrightarrow",
        generated_reference="(n/a — false positive in validator)",
        root_cause="asset_validation WORKSPACE_PATH_RE matched TeX T:\\ as drive letter",
        resolution="Tightened WORKSPACE_PATH_RE to real path prefixes only",
        status="resolved",
    ),
]


def reference_resolution_report() -> list[dict]:
    return [r.to_dict() for r in PHASE5_REFERENCE_FIXES]


def summarize_plan(plan: SyncPlan) -> dict:
    counts: dict[str, int] = {}
    for op in plan.operations:
        counts[op.op_type.value] = counts.get(op.op_type.value, 0) + 1
    assets = plan.asset_manifest
    asset_summary = assets.summary.to_dict() if assets else {}
    return {
        "operations": counts,
        "blocking": plan.blocking_count,
        "publication_ready": plan.validation_publication_ready,
        "fingerprint_changed": plan.fingerprint_changed,
        "assets": asset_summary,
        "reference_fixes_phase5": reference_resolution_report(),
    }