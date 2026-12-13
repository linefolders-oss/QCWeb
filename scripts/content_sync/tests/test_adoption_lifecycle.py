"""Regression tests: adoption ownership transition and sync idempotency."""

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

from content_sync.config import ENV_SOURCE_ROOT, get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402
from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH  # noqa: E402
from content_sync.plan_approval import build_content_plan_snapshot, save_approved_plan  # noqa: E402
from content_sync.sync_baseline import CLASS_DIVERGENT_PROTECTED, CLASS_SOURCE_MANAGED, build_baseline_state  # noqa: E402
from content_sync.sync_conflicts import ConflictResolution, load_resolutions  # noqa: E402
from content_sync.sync_executor import SyncApplyError, apply_sync_plan  # noqa: E402
from content_sync.sync_planner import SyncOpType, build_sync_plan  # noqa: E402
from content_sync.sync_state import load_sync_state, save_sync_state  # noqa: E402

PILOT_ID = "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations"
LF_REL = "BasicMaths/Essence of linear algebra/05-Three-Dimensional Linear Transformations"
EMBED_LESSON = "basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices"
LF_ROOT_REAL = Path(
    r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics"
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _pilot_available() -> bool:
    try:
        entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == PILOT_ID)
        return entry.destination_mdx_path(_ROOT).is_file() and (LF_ROOT_REAL / LF_REL).is_dir()
    except StopIteration:
        return False


class TestAdoptionLifecycle(unittest.TestCase):
    def _isolated_pilot_env(self):
        tmp = tempfile.mkdtemp(prefix="qm-adopt-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        root = Path(tmp)
        lf_root = root / "linefolders"
        lf_lesson = lf_root / LF_REL
        shutil.copytree(LF_ROOT_REAL / LF_REL, lf_lesson)
        (lf_root / "ClassNotes").mkdir(parents=True, exist_ok=True)
        (lf_root / "MyNotes").mkdir(exist_ok=True)
        (lf_root / "embed").mkdir(exist_ok=True)

        entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == PILOT_ID)
        site = root / "site"
        dest_mdx = site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        dest_mdx.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(entry.destination_mdx_path(_ROOT), dest_mdx)
        assets = entry.raw.get("destination_assets")
        if assets:
            pub_src = _ROOT / "public" / assets
            if pub_src.is_dir():
                shutil.copytree(pub_src, site / "public" / assets, dirs_exist_ok=True)
        (site / "public").mkdir(parents=True, exist_ok=True)

        state_path = root / "sync_state.json"
        resolutions_path = root / "sync_resolutions.json"
        os.environ[ENV_SOURCE_ROOT] = str(lf_root)
        os.environ[ENV_SYNC_STATE_PATH] = str(state_path)
        os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(resolutions_path)
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None))

        cfg = get_source_config()
        state, _, _ = build_baseline_state(cfg, project_root=site)
        save_sync_state(state, state_path)
        src_md = entry.source_markdown_path(cfg)
        dest_hash = _sha256_file(dest_mdx)
        src_hash = _sha256_file(src_md) if src_md else None
        proposed = {
            "lesson_id": PILOT_ID,
            "decision": "adopt_source",
            "source_sha256": src_hash,
            "destination_sha256": dest_hash,
            "notes": "isolated adoption test",
        }
        resolutions_path.write_text(
            json.dumps({"version": 1, "resolutions": [proposed]}, indent=2),
            encoding="utf-8",
        )
        return root, site, entry, cfg, state_path, resolutions_path, proposed, dest_mdx, src_md

    @unittest.skipUnless(_pilot_available(), "pilot Linefolders + published MDX required")
    def test_pilot_full_lifecycle_idempotent(self) -> None:
        root, site, entry, cfg, state_path, resolutions_path, proposed, dest_mdx, src_md = (
            self._isolated_pilot_env()
        )

        plan0 = build_sync_plan(cfg, project_root=site, state=load_sync_state(state_path), lesson=PILOT_ID)
        op0 = next(o for o in plan0.operations if o.lesson_id == PILOT_ID)
        self.assertEqual(op0.op_type, SyncOpType.UPDATE)
        self.assertEqual(op0.reason, "initial_adopt_source")

        plan_path = root / "plan.json"
        snap = build_content_plan_snapshot(
            plan=plan0,
            state=load_sync_state(state_path),
            config=cfg,
            project_root=site,
            scope={"lesson": PILOT_ID},
        )
        save_approved_plan(plan_path, snap)
        apply_sync_plan(plan0, project_root=site, apply=True, state_path=state_path)

        rec = load_sync_state(state_path).lessons[PILOT_ID]
        self.assertEqual(rec.classification, CLASS_SOURCE_MANAGED)
        self.assertTrue(rec.adoption_resolution_digest)

        for _ in range(3):
            plan_r = build_sync_plan(
                cfg, project_root=site, state=load_sync_state(state_path), lesson=PILOT_ID
            )
            op_r = next(o for o in plan_r.operations if o.lesson_id == PILOT_ID)
            self.assertEqual(op_r.op_type, SyncOpType.SKIP_UNCHANGED, op_r.reason)
            before = dest_mdx.read_bytes()
            result = apply_sync_plan(plan_r, project_root=site, apply=True, state_path=state_path)
            self.assertEqual(result.files_written, 0)
            self.assertFalse(result.state_updated)
            self.assertEqual(dest_mdx.read_bytes(), before)

        marker = "<!-- QM-ADOPT-LIFECYCLE-MARKER -->"
        src_md.write_text(src_md.read_text(encoding="utf-8").rstrip() + f"\n\n{marker}\n", encoding="utf-8")
        plan_u1 = build_sync_plan(
            cfg, project_root=site, state=load_sync_state(state_path), lesson=PILOT_ID
        )
        op_u1 = next(o for o in plan_u1.operations if o.lesson_id == PILOT_ID)
        self.assertEqual(op_u1.op_type, SyncOpType.UPDATE)
        apply_sync_plan(plan_u1, project_root=site, apply=True, state_path=state_path)
        self.assertIn(marker, dest_mdx.read_text(encoding="utf-8"))

        plan_u2 = build_sync_plan(
            cfg, project_root=site, state=load_sync_state(state_path), lesson=PILOT_ID
        )
        self.assertEqual(
            next(o for o in plan_u2.operations if o.lesson_id == PILOT_ID).op_type,
            SyncOpType.SKIP_UNCHANGED,
        )

        src_md.write_text(src_md.read_text(encoding="utf-8") + "\nSecond edit.\n", encoding="utf-8")
        plan_u3 = build_sync_plan(
            cfg, project_root=site, state=load_sync_state(state_path), lesson=PILOT_ID
        )
        self.assertEqual(
            next(o for o in plan_u3.operations if o.lesson_id == PILOT_ID).op_type,
            SyncOpType.UPDATE,
        )
        apply_sync_plan(plan_u3, project_root=site, apply=True, state_path=state_path)
        self.assertEqual(
            load_sync_state(state_path).lessons[PILOT_ID].classification,
            CLASS_SOURCE_MANAGED,
        )

        manual = dest_mdx.read_text(encoding="utf-8").replace(marker, "<!-- manual-site-edit -->")
        dest_mdx.write_text(manual, encoding="utf-8")
        plan_c = build_sync_plan(
            cfg, project_root=site, state=load_sync_state(state_path), lesson=PILOT_ID
        )
        ops_c = [o for o in plan_c.operations if o.lesson_id == PILOT_ID]
        self.assertTrue(
            any(o.op_type == SyncOpType.CONFLICT and o.blocking for o in ops_c)
        )

    def test_stale_adopt_resolution_blocked_at_apply(self) -> None:
        from unittest.mock import MagicMock, patch

        from content_sync.mapping import ContentMapEntry
        from content_sync.sync_planner import SyncPlan, SyncOperation
        from content_sync.sync_state import empty_state, LessonSyncRecord

        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            docs = site / "src/content/docs/qm/lesson.mdx"
            docs.parent.mkdir(parents=True)
            docs.write_text("---\ntitle: L\n---\n\n# Body\n", encoding="utf-8")
            src = Path(tmp) / "lf/notes.md"
            src.parent.mkdir(parents=True)
            src.write_text("# Body\n", encoding="utf-8")
            state_path = Path(tmp) / "state.json"
            res_path = Path(tmp) / "res.json"
            res_path.write_text(
                json.dumps(
                    {
                        "version": 1,
                        "resolutions": [
                            {
                                "lesson_id": "qm/lesson",
                                "decision": "adopt_source",
                                "source_sha256": "stale",
                                "destination_sha256": _sha256_file(docs),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            state = empty_state()
            state.lessons["qm/lesson"] = LessonSyncRecord(
                lesson_id="qm/lesson",
                classification=CLASS_DIVERGENT_PROTECTED,
                destination_mdx="qm/lesson.mdx",
                source_sha256=_sha256_file(src),
                published_mdx_sha256=_sha256_file(docs),
            )
            save_sync_state(state, state_path)
            os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(res_path)
            entry = ContentMapEntry(
                raw={
                    "slug": "qm/lesson",
                    "conversion_profile": "qm_classnotes",
                    "source_directory": ".",
                    "source_markdown": "notes.md",
                    "destination_mdx": "qm/lesson.mdx",
                    "destination_assets": "qm/assets",
                    "title": "L",
                }
            )
            cm = MagicMock()
            cm.by_slug.return_value = {"qm/lesson": entry}
            plan = SyncPlan(
                operations=[
                    SyncOperation(
                        SyncOpType.UPDATE,
                        lesson_id="qm/lesson",
                        source_sha256=_sha256_file(src),
                        prepared_sha256="a",
                    )
                ]
            )
            try:
                with patch("content_sync.sync_executor.load_content_map", return_value=cm):
                    with patch.object(entry, "source_markdown_path", return_value=src):
                        with patch(
                            "content_sync.sync_executor._convert_entry_body",
                            return_value=("# Body\n", []),
                        ):
                            with self.assertRaises(SyncApplyError):
                                apply_sync_plan(
                                    plan,
                                    project_root=site,
                                    apply=True,
                                    state_path=state_path,
                                )
            finally:
                os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None)


class TestFrontmatterImportsLesson(unittest.TestCase):
    @unittest.skipUnless(_pilot_available(), "linefolders required")
    def test_lesson_embed_import_preserved_on_adopt(self) -> None:
        entry = next(
            e for e in load_content_map().trackable_lesson_entries() if e.slug == EMBED_LESSON
        )
        mdx = entry.destination_mdx_path(_ROOT)
        if not mdx.is_file():
            self.skipTest("embed lesson MDX missing")
        text = mdx.read_text(encoding="utf-8")
        self.assertIn("LessonEmbed", text)


if __name__ == "__main__":
    unittest.main()