"""Shared asset explicit reconciliation — planner / executor / plan fingerprint."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_manifest import (  # noqa: E402
    AssetComparisonStatus,
    AssetManifest,
    AssetManifestEntry,
    AssetProcessing,
    AssetType,
    SharedAssetStatus,
)
from content_sync.config import ENV_SOURCE_ROOT, get_source_config  # noqa: E402
from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH  # noqa: E402
from content_sync.plan_approval import build_content_plan_snapshot, fingerprint_snapshot, save_approved_plan, verify_approved_plan  # noqa: E402
from content_sync.shared_asset_reconciliation import (  # noqa: E402
    DECISION_RECONCILE_PREPARED_ASSET,
    collect_unresolved_shared_asset_issues,
    resolution_allows_prepared_asset_reconcile,
)
from content_sync.sync_executor import SyncApplyError, apply_sync_plan  # noqa: E402
from content_sync.sync_planner import SyncOpType, build_sync_plan  # noqa: E402
from content_sync.sync_state import LessonSyncRecord, SyncState, load_sync_state, save_sync_state  # noqa: E402

SHARED_DEST = "demo/shared/animation.html"


def _h(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _shared_entry(*, prepared: str, dest: str, status: AssetComparisonStatus) -> AssetManifestEntry:
    return AssetManifestEntry(
        source="linefolders/demo/animation.html",
        destination=SHARED_DEST,
        asset_type=AssetType.HTML,
        processing=AssetProcessing.PATCH_AND_COPY,
        owner_lesson_id="lesson-a",
        associated_lesson_ids=["lesson-b"],
        comparison_status=status,
        shared=SharedAssetStatus.SHARED,
        source_sha256=_h("src"),
        prepared_sha256=prepared,
        destination_sha256=dest,
        destination_exists=True,
    )


class TestSharedAssetReconciliation(unittest.TestCase):
    def test_unapproved_shared_blocks_planner_publication(self) -> None:
        manifest = AssetManifest()
        manifest.entries.append(
            _shared_entry(
                prepared="prep1",
                dest="live1",
                status=AssetComparisonStatus.PREPARED_DIFFERENCE,
            )
        )
        issues = collect_unresolved_shared_asset_issues(manifest, {}, scope_lesson_ids={"lesson-a"})
        self.assertEqual(len(issues), 1)
        off_scope = collect_unresolved_shared_asset_issues(manifest, {}, scope_lesson_ids={"other"})
        self.assertEqual(len(off_scope), 0)
        empty_scope = collect_unresolved_shared_asset_issues(manifest, {}, scope_lesson_ids=set())
        self.assertEqual(len(empty_scope), 0)
        self.assertIn("shared_asset_requires_explicit_resolution", issues[0].blocking_reason)

    def test_valid_hash_bound_resolution_allows(self) -> None:
        from content_sync.sync_conflicts import ConflictResolution

        entry = _shared_entry(
            prepared="prep1",
            dest="live1",
            status=AssetComparisonStatus.PREPARED_DIFFERENCE,
        )
        res = {
            SHARED_DEST: ConflictResolution(
                lesson_id="lesson-a",
                decision=DECISION_RECONCILE_PREPARED_ASSET,
                asset_destination=SHARED_DEST,
                source_sha256=_h("src"),
                prepared_sha256="prep1",
                destination_sha256="live1",
            )
        }
        self.assertTrue(resolution_allows_prepared_asset_reconcile(res, entry))

    def test_stale_source_hash_rejects(self) -> None:
        from content_sync.sync_conflicts import ConflictResolution

        entry = _shared_entry(
            prepared="prep1",
            dest="live1",
            status=AssetComparisonStatus.PREPARED_DIFFERENCE,
        )
        res = {
            SHARED_DEST: ConflictResolution(
                lesson_id="lesson-a",
                decision=DECISION_RECONCILE_PREPARED_ASSET,
                asset_destination=SHARED_DEST,
                source_sha256="wrong",
                prepared_sha256="prep1",
                destination_sha256="live1",
            )
        }
        self.assertFalse(resolution_allows_prepared_asset_reconcile(res, entry))

    def test_stale_destination_hash_rejects(self) -> None:
        from content_sync.sync_conflicts import ConflictResolution

        entry = _shared_entry(
            prepared="prep1",
            dest="live1",
            status=AssetComparisonStatus.PREPARED_DIFFERENCE,
        )
        res = {
            SHARED_DEST: ConflictResolution(
                lesson_id="lesson-a",
                decision=DECISION_RECONCILE_PREPARED_ASSET,
                asset_destination=SHARED_DEST,
                source_sha256=_h("src"),
                prepared_sha256="prep1",
                destination_sha256="wrong",
            )
        }
        self.assertFalse(resolution_allows_prepared_asset_reconcile(res, entry))

    def test_resolution_digest_in_plan_fingerprint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res_path = Path(tmp) / "sync_resolutions.json"
            res_path.write_text(
                json.dumps(
                    {
                        "resolutions": [
                            {
                                "lesson_id": "lesson-a",
                                "decision": DECISION_RECONCILE_PREPARED_ASSET,
                                "asset_destination": SHARED_DEST,
                                "prepared_sha256": "p",
                                "destination_sha256": "d",
                                "source_sha256": "s",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(res_path)
            try:
                from content_sync.sync_planner import SyncPlan

                plan = SyncPlan()
                plan.validation_publication_ready = True
                snap1 = build_content_plan_snapshot(
                    plan=plan,
                    state=None,
                    config=get_source_config(),
                    project_root=_ROOT,
                    scope={},
                )
                fp1 = fingerprint_snapshot(snap1)
                res_path.write_text(
                    json.dumps(
                        {
                            "resolutions": [
                                {
                                    "lesson_id": "lesson-a",
                                    "decision": DECISION_RECONCILE_PREPARED_ASSET,
                                    "asset_destination": SHARED_DEST,
                                    "prepared_sha256": "p2",
                                    "destination_sha256": "d",
                                    "source_sha256": "s",
                                }
                            ]
                        }
                    ),
                    encoding="utf-8",
                )
                snap2 = build_content_plan_snapshot(
                    plan=plan,
                    state=None,
                    config=get_source_config(),
                    project_root=_ROOT,
                    scope={},
                )
                fp2 = fingerprint_snapshot(snap2)
                self.assertNotEqual(fp1, fp2)
            finally:
                os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None)


if __name__ == "__main__":
    unittest.main()