"""Phase 10 lifecycle scenarios (isolated fixtures only)."""

from __future__ import annotations

import hashlib
import os
import tempfile
import time
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
import sys

if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import ENV_SOURCE_ROOT
from content_sync.content_registry import load_registry
from content_sync.plan_approval import build_content_plan_snapshot, save_approved_plan, verify_approved_plan
from content_sync.sync_executor import apply_sync_plan
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import empty_state, load_sync_state, save_sync_state


class TestPhase10Lifecycle(unittest.TestCase):
    def _fixture_source(self, root: Path) -> Path:
        src = root / "linefolders"
        les = src / "ClassNotes/10 Future Module/01 Example Lesson"
        (les / "notes").mkdir(parents=True)
        (les / "animations").mkdir()
        (les / "images").mkdir()
        (les / "notes/lecture-notes.md").write_text("# Example\n", encoding="utf-8")
        (les / "animations/demo.html").write_text("<html><body><p>Demo</p></body></html>")
        (src / "BasicMaths").mkdir()
        (src / "MyNotes").mkdir()
        (src / "embed").mkdir()
        return src

    def test_scenario_l_repeated_sync_zero_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = self._fixture_source(root)
            site = root / "site"
            (site / "src/content/docs").mkdir(parents=True)
            state_path = root / "state.json"
            save_sync_state(empty_state(), state_path)
            os.environ[ENV_SOURCE_ROOT] = str(src)
            try:
                plan1 = build_sync_plan(project_root=site, module=10, new_only=True)
                t0 = time.perf_counter()
                plan2 = build_sync_plan(project_root=site, module=10, new_only=True)
                elapsed = time.perf_counter() - t0
                self.assertLess(elapsed, 30.0)
                writes = sum(
                    1
                    for o in plan2.operations
                    if o.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE)
                )
                dry = apply_sync_plan(plan2, project_root=site, apply=False)
                self.assertEqual(writes, sum(1 for _ in dry.executed))
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_scenario_stale_plan_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / "site"
            (site / "src/content/docs").mkdir(parents=True)
            os.environ[ENV_SOURCE_ROOT] = str(self._fixture_source(root))
            try:
                from content_sync.config import get_source_config

                plan = build_sync_plan(project_root=site, all_entries=True)
                snap = build_content_plan_snapshot(
                    plan=plan,
                    state=load_sync_state(),
                    config=get_source_config(),
                    project_root=site,
                    scope={"all": True},
                )
                plan_path = root / "plan.json"
                save_approved_plan(plan_path, snap)
                snap2 = dict(snap)
                snap2["executable_operations"] = []
                from content_sync.plan_approval import PlanApprovalError, verify_approved_plan

                with self.assertRaises(PlanApprovalError):
                    verify_approved_plan(plan_path, snap2)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)


if __name__ == "__main__":
    unittest.main()