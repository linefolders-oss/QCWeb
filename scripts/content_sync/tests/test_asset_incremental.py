"""Incremental asset sync: CRLF-safe comparison and pilot asset preview."""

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

from content_sync.asset_discovery import build_manifest_entry, sha256_file
from content_sync.asset_manifest import AssetComparisonStatus, AssetManifest, AssetManifestEntry, AssetProcessing, AssetType
from content_sync.asset_sync import build_asset_manifest
from content_sync.assets import copy_and_patch_html, semantic_prepared_html_sha256
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import ContentMapEntry, load_content_map
from content_sync.paths import ENV_SYNC_STATE_PATH
from content_sync.plan_approval import build_content_plan_snapshot, fingerprint_snapshot
from content_sync.sync_executor import apply_sync_plan
from content_sync.sync_planner import SyncOpType, SyncOperation, build_sync_plan
from content_sync.sync_state import LessonSyncRecord, SyncState, load_sync_state, save_sync_state

PILOT_ID = "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations"
LF_REL = "BasicMaths/Essence of linear algebra/05-Three-Dimensional Linear Transformations"
LF_ROOT_REAL = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")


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


class TestAssetIncremental(unittest.TestCase):
    def test_crlf_on_disk_still_identical_in_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            src_root = Path(tmp) / "lf"
            les = src_root / "Area" / "01 Lesson" / "animations"
            les.mkdir(parents=True)
            html = les / "demo.html"
            html.write_text("<html><body><p>Hi</p></body></html>", encoding="utf-8", newline="\n")
            entry = ContentMapEntry(
                raw={
                    "slug": "area/lesson",
                    "source_directory": "Area/01 Lesson",
                    "destination_mdx": "area/lesson.mdx",
                    "destination_assets": "area/lesson",
                    "title": "Test",
                }
            )
            cfg = get_source_config(src_root)
            dest = site / "public" / "area" / "lesson" / "animations" / "demo.html"
            copy_and_patch_html(html, dest)
            dest.write_bytes(dest.read_bytes().replace(b"\n", b"\r\n"))
            me = build_manifest_entry(html, entry, cfg, les.parent, site)
            self.assertEqual(me.comparison_status, AssetComparisonStatus.IDENTICAL)

    def test_executor_skips_identical_html_in_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / "site"
            src_root = root / "lf"
            les = src_root / LF_REL
            shutil.copytree(LF_ROOT_REAL / LF_REL, les)
            (src_root / "ClassNotes").mkdir()
            (src_root / "MyNotes").mkdir()
            (src_root / "embed").mkdir()
            entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == PILOT_ID)
            dest_mdx = site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
            dest_mdx.parent.mkdir(parents=True)
            shutil.copy2(entry.destination_mdx_path(_ROOT), dest_mdx)
            assets_rel = entry.raw["destination_assets"]
            shutil.copytree(_ROOT / "public" / assets_rel, site / "public" / assets_rel, dirs_exist_ok=True)
            html_paths = list((site / "public" / assets_rel / "animations").glob("*.html"))
            before = {p: p.read_bytes() for p in html_paths}
            state_path = root / "state.json"
            os.environ[ENV_SOURCE_ROOT] = str(src_root)
            os.environ[ENV_SYNC_STATE_PATH] = str(state_path)
            try:
                src_md = entry.source_markdown_path(get_source_config())
                prior_src_hash = _sha256_file(src_md)
                save_sync_state(
                    SyncState(
                        lessons={
                            PILOT_ID: LessonSyncRecord(
                                lesson_id=PILOT_ID,
                                classification="source_managed",
                                destination_mdx=entry.raw["destination_mdx"],
                                source_sha256=prior_src_hash,
                                published_mdx_sha256=_sha256_file(dest_mdx),
                                sync_status="published",
                            )
                        }
                    ),
                    state_path,
                )
                src_md.write_text(
                    src_md.read_text(encoding="utf-8") + "\n\n## Recap\n\nEdited in LF only.\n",
                    encoding="utf-8",
                )
                plan = build_sync_plan(project_root=site, lesson=PILOT_ID)
                plan.operations = [o for o in plan.operations if o.op_type == SyncOpType.UPDATE]
                self.assertEqual(len(plan.operations), 1)
                html_entries = [
                    e for e in plan.asset_manifest.entries if e.asset_type == AssetType.HTML and PILOT_ID in e.associated_lesson_ids
                ]
                self.assertEqual(len(html_entries), 2)
                self.assertTrue(all(e.comparison_status == AssetComparisonStatus.IDENTICAL for e in html_entries))
                op = plan.operations[0]
                self.assertNotEqual(op.source_sha256, prior_src_hash)
                res = apply_sync_plan(
                    plan,
                    project_root=site,
                    apply=True,
                    state_path=state_path,
                    registry_path=root / "reg.json",
                )
                for p, blob in before.items():
                    self.assertEqual(p.read_bytes(), blob, msg=str(p))
                st = load_sync_state(state_path)
                self.assertGreaterEqual(len(st.lessons[PILOT_ID].asset_destinations), 2)
                self.assertGreaterEqual(res.files_written, 1)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)
                os.environ.pop(ENV_SYNC_STATE_PATH, None)

    @unittest.skipUnless(_pilot_available(), "pilot lesson / Linefolders unavailable")
    def test_production_pilot_html_prepared_differences_zero(self) -> None:
        cfg = get_source_config()
        manifest = build_asset_manifest(cfg, lesson=PILOT_ID, project_root=_ROOT)
        htmls = [
            e for e in manifest.entries if e.owner_lesson_id == PILOT_ID and e.asset_type == AssetType.HTML
        ]
        self.assertEqual(len(htmls), 2, [e.source for e in manifest.entries])
        self.assertEqual(manifest.summary.prepared_differences, 0)
        self.assertGreaterEqual(manifest.summary.identical_assets, 3)

    def test_html_source_change_changes_approval_fingerprint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            src_root = Path(tmp) / "lf"
            les = src_root / "Area" / "01 Lesson" / "animations"
            les.mkdir(parents=True)
            (src_root / "Area" / "01 Lesson" / "notes").mkdir(parents=True)
            (src_root / "Area" / "01 Lesson" / "notes" / "lecture-notes.md").write_text("# S\n", encoding="utf-8")
            html = les / "demo.html"
            html.write_text("<html><body>A</body></html>", encoding="utf-8")
            os.environ[ENV_SOURCE_ROOT] = str(src_root)
            cfg = get_source_config()
            copy_and_patch_html(html, site / "public" / "area" / "lesson" / "animations" / "demo.html")
            entry = ContentMapEntry(
                raw={
                    "slug": "area/lesson",
                    "source_directory": "Area/01 Lesson",
                    "destination_mdx": "area/lesson.mdx",
                    "destination_assets": "area/lesson",
                    "conversion_profile": "essence_chapter",
                    "source_markdown": "notes/lecture-notes.md",
                }
            )
            me1 = build_manifest_entry(html, entry, cfg, les.parent, site)
            html.write_text("<html><body>B</body></html>", encoding="utf-8")
            me2 = build_manifest_entry(html, entry, cfg, les.parent, site)
            self.assertEqual(me1.comparison_status, AssetComparisonStatus.IDENTICAL)
            self.assertEqual(me2.comparison_status, AssetComparisonStatus.PREPARED_DIFFERENCE)
            os.environ.pop(ENV_SOURCE_ROOT, None)


if __name__ == "__main__":
    unittest.main()