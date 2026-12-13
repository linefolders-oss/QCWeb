"""Publication readiness for --lesson scoped sync plans."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_preview import run_asset_preview
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import load_content_map
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import load_sync_state

PILOT_ID = "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations"
LF_ROOT = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")


class TestLessonScopePublicationReady(unittest.TestCase):
    def test_lesson_scope_asset_manifest_not_global_conflict(self) -> None:
        if not LF_ROOT.is_dir():
            self.skipTest("Linefolders not available")
        try:
            next(e for e in load_content_map().trackable_lesson_entries() if e.slug == PILOT_ID)
        except StopIteration:
            self.skipTest("pilot lesson not in map")
        os.environ[ENV_SOURCE_ROOT] = str(LF_ROOT)
        try:
            report = run_asset_preview(lesson=PILOT_ID, stage_in_memory=False)
            manifest = report.manifest
            self.assertFalse(manifest.global_conflicts)
            self.assertGreaterEqual(manifest.summary.lessons_inspected, 1)
            self.assertTrue(report.publication_ready)
        finally:
            os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_lesson_scope_sync_plan_publication_ready(self) -> None:
        state = load_sync_state()
        if state is None:
            self.skipTest("production baseline not initialized")
        if not LF_ROOT.is_dir():
            self.skipTest("Linefolders not available")
        os.environ[ENV_SOURCE_ROOT] = str(LF_ROOT)
        try:
            plan = build_sync_plan(
                get_source_config(),
                project_root=_ROOT,
                state=state,
                lesson=PILOT_ID,
            )
            pilot_ops = [o for o in plan.operations if o.lesson_id == PILOT_ID]
            self.assertTrue(pilot_ops)
            self.assertEqual(plan.blocking_count, 0)
            self.assertTrue(plan.validation_publication_ready)
            self.assertFalse(plan.asset_manifest.global_conflicts)
        finally:
            os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_unscoped_manifest_still_requires_scope_hint(self) -> None:
        if not LF_ROOT.is_dir():
            self.skipTest("Linefolders not available")
        os.environ[ENV_SOURCE_ROOT] = str(LF_ROOT)
        try:
            report = run_asset_preview(stage_in_memory=False)
            self.assertTrue(report.manifest.global_conflicts)
            self.assertFalse(report.publication_ready)
        finally:
            os.environ.pop(ENV_SOURCE_ROOT, None)


    def test_lesson_scope_without_discovered_assets_still_ready(self) -> None:
        import tempfile

        from content_sync.asset_sync import build_asset_manifest
        from content_sync.mapping import ContentMap, ContentMapEntry

        with tempfile.TemporaryDirectory() as tmp:
            lf = Path(tmp) / "lf"
            les = lf / "BasicMaths" / "Essence" / "01 Test" / "notes"
            les.mkdir(parents=True)
            (les / "lecture-notes.md").write_text("# T\n", encoding="utf-8")
            (lf / "ClassNotes").mkdir()
            (lf / "MyNotes").mkdir()
            (lf / "embed").mkdir()
            slug = "basic-mathematics/essence/01-test"
            entry = ContentMapEntry(
                raw={
                    "slug": slug,
                    "role": "lesson",
                    "conversion_profile": "essence_linear_algebra",
                    "source_directory": "BasicMaths/Essence/01 Test",
                    "source_markdown": "notes/lecture-notes.md",
                    "destination_mdx": f"{slug}.mdx",
                    "destination_assets": slug,
                    "mapping_status": "linefolders_verified",
                }
            )
            import unittest.mock as mock

            os.environ[ENV_SOURCE_ROOT] = str(lf)
            try:
                cfg = get_source_config()
                cm = ContentMap(version=1, entries=[entry])
                with mock.patch("content_sync.asset_sync.load_content_map", return_value=cm):
                    with mock.patch("content_sync.asset_sync.run_discovery") as rd:
                        rd.return_value = mock.MagicMock(entries=[])
                        manifest = build_asset_manifest(cfg, lesson=slug, project_root=_ROOT)
                self.assertFalse(manifest.global_conflicts)
                self.assertEqual(manifest.summary.lessons_inspected, 1)
                with mock.patch("content_sync.asset_preview.load_content_map", return_value=cm):
                    with mock.patch("content_sync.asset_sync.load_content_map", return_value=cm):
                        report = run_asset_preview(lesson=slug, stage_in_memory=False)
                self.assertTrue(report.publication_ready)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)


if __name__ == "__main__":
    unittest.main()