"""Approved plan fingerprint tests."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from content_sync.plan_approval import (
    PlanApprovalError,
    build_content_plan_snapshot,
    fingerprint_snapshot,
    load_approved_plan,
    require_approved_plan_for_apply,
    save_approved_plan,
    verify_approved_plan,
)
from content_sync.sync_planner import SyncOpType, SyncOperation, SyncPlan
from content_sync.config import get_source_config


class TestPlanApproval(unittest.TestCase):
    def test_stale_plan_rejected(self) -> None:
        plan = SyncPlan(
            operations=[
                SyncOperation(SyncOpType.CREATE, lesson_id="qm/x", destination_mdx="qm/x.mdx")
            ],
            validation_publication_ready=True,
        )
        project = Path(tempfile.mkdtemp())
        snap = build_content_plan_snapshot(
            plan=plan,
            state=None,
            config=get_source_config(Path(tempfile.mkdtemp())),
            project_root=project,
            scope={"all": True},
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            save_approved_plan(path, snap)
            approved = load_approved_plan(path)
            snap2 = dict(snap)
            snap2["executable_operations"] = []
            with self.assertRaises(PlanApprovalError):
                verify_approved_plan(path, snap2)
            self.assertEqual(approved["fingerprint"], fingerprint_snapshot(snap))

    def test_executable_assets_in_fingerprint(self) -> None:
        from content_sync.asset_manifest import (
            AssetComparisonStatus,
            AssetManifest,
            AssetManifestEntry,
            AssetProcessing,
            AssetType,
        )

        manifest = AssetManifest(
            entries=[
                AssetManifestEntry(
                    source="a/demo.html",
                    destination="lesson/demo.html",
                    asset_type=AssetType.HTML,
                    processing=AssetProcessing.PATCH_AND_COPY,
                    owner_lesson_id="qm/x",
                    comparison_status=AssetComparisonStatus.IDENTICAL,
                    source_sha256="s1",
                    prepared_sha256="p1",
                    destination_sha256="p1",
                    destination_exists=True,
                )
            ]
        )
        plan = SyncPlan(
            operations=[
                SyncOperation(
                    SyncOpType.UPDATE,
                    lesson_id="qm/x",
                    destination_mdx="qm/x.mdx",
                    source_sha256="a",
                    prepared_sha256="b",
                    published_sha256="c",
                )
            ],
            validation_publication_ready=True,
            scope_lesson_ids=["qm/x"],
            asset_manifest=manifest,
        )
        project = Path(tempfile.mkdtemp())
        snap = build_content_plan_snapshot(
            plan=plan,
            state=None,
            config=get_source_config(Path(tempfile.mkdtemp())),
            project_root=project,
            scope={"lesson": "qm/x"},
        )
        self.assertEqual(len(snap["executable_assets"]), 1)
        snap2 = copy.deepcopy(snap)
        snap2["executable_assets"][0]["prepared_sha256"] = "changed"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            save_approved_plan(path, snap)
            with self.assertRaises(PlanApprovalError):
                verify_approved_plan(path, snap2)

    def test_registry_digest_change_rejects_stale_plan(self) -> None:
        plan = SyncPlan(
            operations=[
                SyncOperation(
                    SyncOpType.UPDATE,
                    lesson_id="qm/x",
                    destination_mdx="qm/x.mdx",
                    source_sha256="a",
                    prepared_sha256="b",
                    published_sha256="c",
                )
            ],
            validation_publication_ready=True,
        )
        project = Path(tempfile.mkdtemp())
        snap = build_content_plan_snapshot(
            plan=plan,
            state=None,
            config=get_source_config(Path(tempfile.mkdtemp())),
            project_root=project,
            scope={"lesson": "qm/x"},
        )
        snap2 = dict(snap)
        snap2["registry_digest"] = '{"entries": [{"slug": "leaked"}], "schema": "qm-registered-content", "version": 1}'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            save_approved_plan(path, snap)
            with self.assertRaises(PlanApprovalError):
                verify_approved_plan(path, snap2)

    def test_production_apply_requires_approved_plan(self) -> None:
        root = Path(__file__).resolve().parents[3]
        snap = {"schema": "qm-content-approved-plan", "version": 1}
        with self.assertRaises(PlanApprovalError):
            require_approved_plan_for_apply(
                apply=True,
                project_root=root,
                production_root=root,
                approved_plan_path=None,
                current_snapshot=snap,  # type: ignore[arg-type]
            )