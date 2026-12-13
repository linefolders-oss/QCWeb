"""Changing source asset A must not overwrite manually edited destination asset B."""

from __future__ import annotations

import hashlib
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

from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import load_content_map
from content_sync.paths import ENV_SYNC_STATE_PATH
from content_sync.sync_executor import apply_sync_plan
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_baseline import build_baseline_state
from content_sync.sync_state import LessonSyncRecord, SyncState, load_sync_state, save_sync_state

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


class TestSiblingManualDestProtected(unittest.TestCase):
    @unittest.skipUnless(_available(), "Ch.03 Linefolders + published MDX required")
    def test_source_change_on_a_does_not_overwrite_manual_b(self) -> None:
        tmp = tempfile.mkdtemp(prefix="qm-ch03-sibling-")
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        root = Path(tmp)
        lf_root = root / "linefolders"
        shutil.copytree(LF_ROOT_REAL / LF_REL, lf_root / LF_REL)
        for name in ("ClassNotes", "MyNotes", "embed"):
            (lf_root / name).mkdir(parents=True, exist_ok=True)

        entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == LESSON_ID)
        site = root / "site"
        pub_mdx = site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        pub_mdx.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(entry.destination_mdx_path(_ROOT), pub_mdx)
        assets_rel = entry.raw["destination_assets"]
        shutil.copytree(_ROOT / "public" / assets_rel, site / "public" / assets_rel, dirs_exist_ok=True)

        os.environ[ENV_SOURCE_ROOT] = str(lf_root)
        state_path = root / "sync_state.json"
        os.environ[ENV_SYNC_STATE_PATH] = str(state_path)
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))

        cfg = get_source_config()
        src_md = entry.source_markdown_path(cfg)
        h_md = _sha256_file(src_md)
        pub_mdx = site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        h_pub = _sha256_file(pub_mdx)

        state0, _, _ = build_baseline_state(cfg, project_root=site)
        save_sync_state(state0, state_path)
        plan0 = build_sync_plan(
            cfg, project_root=site, state=load_sync_state(state_path), lesson=LESSON_ID
        )
        html_entries = [
            e
            for e in plan0.asset_manifest.entries
            if e.destination.endswith(".html")
            and LESSON_ID in e.associated_lesson_ids
        ]
        self.assertGreaterEqual(len(html_entries), 2)
        a_rel = html_entries[0].destination
        b_rel = html_entries[1].destination
        a_name = Path(a_rel).name
        b_name = Path(b_rel).name

        dest_b = site / "public" / b_rel
        manual_marker = "\n<!-- MANUAL-B-DEST-ONLY -->\n"
        dest_b.write_text(dest_b.read_text(encoding="utf-8") + manual_marker, encoding="utf-8")
        b_bytes_manual = dest_b.read_bytes()

        lf_a = lf_root / LF_REL / "animations" / a_name
        lf_a.write_text(
            lf_a.read_text(encoding="utf-8").replace("</body>", "<p>SOURCE-A-EDIT</p></body>"),
            encoding="utf-8",
        )
        a_src_hash = _sha256_file(lf_a)
        b_src = lf_root / LF_REL / "animations" / b_name
        b_src_hash = _sha256_file(b_src)

        asset_src_before_a = next(
            e.source_sha256 for e in plan0.asset_manifest.entries if e.destination == a_rel
        )
        save_sync_state(
            SyncState(
                lessons={
                    LESSON_ID: LessonSyncRecord(
                        lesson_id=LESSON_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=h_md,
                        published_mdx_sha256=h_pub,
                        sync_status="published",
                        asset_source_hashes={
                            a_rel: asset_src_before_a,
                            b_rel: b_src_hash,
                        },
                        asset_destinations={a_rel: "recorded-a", b_rel: "recorded-b"},
                    )
                }
            ),
            state_path,
        )

        plan = build_sync_plan(
            cfg, project_root=site, state=load_sync_state(state_path), lesson=LESSON_ID
        )
        op = next(o for o in plan.operations if o.lesson_id == LESSON_ID)
        self.assertEqual(op.op_type, SyncOpType.UPDATE)
        self.assertEqual(op.reason, "assets changed")

        a_before = (site / "public" / a_rel).read_bytes()
        apply_sync_plan(plan, project_root=site, apply=True, state_path=state_path)
        self.assertNotEqual((site / "public" / a_rel).read_bytes(), a_before)
        self.assertEqual(dest_b.read_bytes(), b_bytes_manual)
        self.assertIn(b"MANUAL-B-DEST-ONLY", dest_b.read_bytes())


if __name__ == "__main__":
    unittest.main()