"""Full isolated adoption workflow for Essence Ch.03 (LessonEmbed + HTML-only sync)."""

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

from content_sync.assets import semantic_prepared_html_sha256
from content_sync.asset_manifest import AssetComparisonStatus, AssetType
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import load_content_map
from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH
from content_sync.plan_approval import build_content_plan_snapshot, save_approved_plan, verify_approved_plan
from content_sync.sync_baseline import CLASS_SOURCE_MANAGED, build_baseline_state
from content_sync.sync_executor import apply_sync_plan
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import load_sync_state, save_sync_state

LESSON_ID = "basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices"
LF_REL = "BasicMaths/Essence of linear algebra/03-Linear Transformations and Matrices"
LF_ROOT_REAL = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _available() -> bool:
    try:
        entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == LESSON_ID)
        return entry.destination_mdx_path(_ROOT).is_file() and (LF_ROOT_REAL / LF_REL).is_dir()
    except StopIteration:
        return False


class TestLesson03EmbedAdoptionIsolated(unittest.TestCase):
    @unittest.skipUnless(_available(), "Ch.03 Linefolders + published MDX required")
    def test_full_lesson_embed_adoption_workflow(self) -> None:
        tmp = tempfile.mkdtemp(prefix="qm-adopt-ch03-")
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        root = Path(tmp)
        lf_root = root / "linefolders"
        shutil.copytree(LF_ROOT_REAL / LF_REL, lf_root / LF_REL)
        for name in ("ClassNotes", "MyNotes", "embed"):
            (lf_root / name).mkdir(parents=True, exist_ok=True)

        entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == LESSON_ID)
        site = root / "site"
        dest_mdx = site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        dest_mdx.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(entry.destination_mdx_path(_ROOT), dest_mdx)
        assets_rel = entry.raw["destination_assets"]
        shutil.copytree(_ROOT / "public" / assets_rel, site / "public" / assets_rel, dirs_exist_ok=True)

        os.environ[ENV_SOURCE_ROOT] = str(lf_root)
        state_path = root / "sync_state.json"
        resolutions_path = root / "sync_resolutions.json"
        os.environ[ENV_SYNC_STATE_PATH] = str(state_path)
        os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(resolutions_path)
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None))

        cfg = get_source_config()
        state, _, _ = build_baseline_state(cfg, project_root=site)
        save_sync_state(state, state_path)
        src_md = entry.source_markdown_path(cfg)
        proposed = {
            "lesson_id": LESSON_ID,
            "decision": "adopt_source",
            "source_sha256": _sha256_file(src_md),
            "destination_sha256": _sha256_file(dest_mdx),
            "notes": "isolated LessonEmbed adoption test",
        }
        resolutions_path.write_text(
            json.dumps({"version": 1, "resolutions": [proposed]}, indent=2),
            encoding="utf-8",
        )

        text_before = dest_mdx.read_text(encoding="utf-8")
        self.assertIn("LessonEmbed", text_before)
        embed_srcs_before = text_before.count('src="/basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices/')

        plan0 = build_sync_plan(cfg, project_root=site, state=load_sync_state(state_path), lesson=LESSON_ID)
        op0 = next(o for o in plan0.operations if o.lesson_id == LESSON_ID)
        self.assertEqual(op0.op_type, SyncOpType.UPDATE)
        self.assertEqual(op0.reason, "initial_adopt_source")
        plan_path = root / "plan-adopt.json"
        snap = build_content_plan_snapshot(
            plan=plan0,
            state=load_sync_state(state_path),
            config=cfg,
            project_root=site,
            scope={"lesson": LESSON_ID},
        )
        save_approved_plan(plan_path, snap)
        verify_approved_plan(plan_path, snap)
        apply_sync_plan(plan0, project_root=site, apply=True, state_path=state_path)

        rec = load_sync_state(state_path).lessons[LESSON_ID]
        self.assertEqual(rec.classification, CLASS_SOURCE_MANAGED)
        self.assertIn("LessonEmbed", dest_mdx.read_text(encoding="utf-8"))
        anim_dir = site / "public" / assets_rel / "animations"
        for pub_html in anim_dir.glob("*.html"):
            lf_html = lf_root / LF_REL / "animations" / pub_html.name
            self.assertEqual(
                semantic_prepared_html_sha256(lf_html),
                semantic_prepared_html_sha256(pub_html),
                msg=pub_html.name,
            )

        marker = "<!-- QM-CH03-MD-MARKER -->"
        src_md.write_text(src_md.read_text(encoding="utf-8").rstrip() + f"\n\n{marker}\n", encoding="utf-8")
        plan_md = build_sync_plan(cfg, project_root=site, state=load_sync_state(state_path), lesson=LESSON_ID)
        apply_sync_plan(plan_md, project_root=site, apply=True, state_path=state_path)
        self.assertIn(marker, dest_mdx.read_text(encoding="utf-8"))
        after_md_embed_refs = dest_mdx.read_text(encoding="utf-8").count(
            'src="/basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices/'
        )
        self.assertGreaterEqual(after_md_embed_refs, embed_srcs_before)

        html_files = list(anim_dir.glob("*.html"))
        self.assertTrue(html_files)
        target = html_files[0]
        before_html = target.read_bytes()
        lf_anim = lf_root / LF_REL / "animations" / target.name
        lf_anim.write_text(
            lf_anim.read_text(encoding="utf-8").replace("</body>", "<p>CH03 HTML EDIT</p></body>"),
            encoding="utf-8",
        )
        mdx_hash_before_html = _sha256_file(dest_mdx)
        plan_html = build_sync_plan(cfg, project_root=site, state=load_sync_state(state_path), lesson=LESSON_ID)
        op_h = next(o for o in plan_html.operations if o.lesson_id == LESSON_ID)
        self.assertEqual(op_h.reason, "assets changed")
        snap_h = build_content_plan_snapshot(
            plan=plan_html,
            state=load_sync_state(state_path),
            config=cfg,
            project_root=site,
            scope={"lesson": LESSON_ID},
        )
        save_approved_plan(root / "plan-html.json", snap_h)
        apply_sync_plan(plan_html, project_root=site, apply=True, state_path=state_path)
        self.assertNotEqual(target.read_bytes(), before_html)
        self.assertEqual(_sha256_file(dest_mdx), mdx_hash_before_html)

        plan_skip = build_sync_plan(cfg, project_root=site, state=load_sync_state(state_path), lesson=LESSON_ID)
        self.assertEqual(
            next(o for o in plan_skip.operations if o.lesson_id == LESSON_ID).op_type,
            SyncOpType.SKIP_UNCHANGED,
        )
        res = apply_sync_plan(plan_skip, project_root=site, apply=True, state_path=state_path)
        self.assertEqual(res.files_written, 0)

        html_entries = [
            e
            for e in plan_skip.asset_manifest.entries
            if LESSON_ID in e.associated_lesson_ids and e.asset_type == AssetType.HTML
        ]
        self.assertTrue(all(e.comparison_status == AssetComparisonStatus.IDENTICAL for e in html_entries))


if __name__ == "__main__":
    unittest.main()