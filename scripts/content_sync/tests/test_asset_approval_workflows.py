"""Isolated workflows for asset approval fingerprints and asset-only sync."""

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

from content_sync.asset_manifest import AssetComparisonStatus, AssetType
from content_sync.assets import copy_and_patch_html
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import load_content_map
from content_sync.paths import ENV_SYNC_STATE_PATH
from content_sync.plan_approval import (
    PlanApprovalError,
    build_content_plan_snapshot,
    load_approved_plan,
    save_approved_plan,
    verify_approved_plan,
)
from content_sync.sync_executor import SyncApplyError, apply_sync_plan
from content_sync.sync_planner import SyncOpType, build_sync_plan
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


def _isolated_pilot_site(tmp: str) -> tuple[Path, Path, Path, object]:
    root = Path(tmp)
    lf_root = root / "linefolders"
    shutil.copytree(LF_ROOT_REAL / LF_REL, lf_root / LF_REL)
    for name in ("ClassNotes", "MyNotes", "embed"):
        (lf_root / name).mkdir(parents=True, exist_ok=True)
    entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == PILOT_ID)
    site = root / "site"
    dest_mdx = site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
    dest_mdx.parent.mkdir(parents=True)
    shutil.copy2(entry.destination_mdx_path(_ROOT), dest_mdx)
    assets_rel = entry.raw["destination_assets"]
    shutil.copytree(_ROOT / "public" / assets_rel, site / "public" / assets_rel, dirs_exist_ok=True)
    state_path = root / "state.json"
    os.environ[ENV_SOURCE_ROOT] = str(lf_root)
    os.environ[ENV_SYNC_STATE_PATH] = str(state_path)
    return site, lf_root, state_path, entry


class TestAssetApprovalWorkflows(unittest.TestCase):
    def test_approved_plan_includes_executable_assets(self) -> None:
        tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        site, _, state_path, entry = _isolated_pilot_site(tmp)
        src_md = entry.source_markdown_path(get_source_config())
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=_sha256_file(src_md),
                        published_mdx_sha256=_sha256_file(site / "src/content/docs" / entry.raw["destination_mdx"]),
                        sync_status="published",
                    )
                }
            ),
            state_path,
        )
        src_md.write_text(src_md.read_text(encoding="utf-8") + "\n\n## Recap\n", encoding="utf-8")
        plan = build_sync_plan(project_root=site, lesson=PILOT_ID)
        snap = build_content_plan_snapshot(
            plan=plan,
            state=load_sync_state(state_path),
            config=get_source_config(),
            project_root=site,
            scope={"lesson": PILOT_ID},
        )
        self.assertIn("executable_assets", snap)
        self.assertGreaterEqual(len(snap["executable_assets"]), 3)
        row = snap["executable_assets"][0]
        self.assertIn("planned_operation", row)
        self.assertIn("dependency_hashes", row)

    def test_stale_plan_rejects_asset_hash_change(self) -> None:
        tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        site, lf_root, state_path, entry = _isolated_pilot_site(tmp)
        cfg = get_source_config()
        src_md = entry.source_markdown_path(cfg)
        prior = _sha256_file(src_md)
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=prior,
                        published_mdx_sha256=_sha256_file(entry.destination_mdx_path(site)),
                        sync_status="published",
                    )
                }
            ),
            state_path,
        )
        plan_path = Path(tmp) / "plan.json"
        snap = build_content_plan_snapshot(
            plan=build_sync_plan(project_root=site, lesson=PILOT_ID),
            state=load_sync_state(state_path),
            config=cfg,
            project_root=site,
            scope={"lesson": PILOT_ID},
        )
        save_approved_plan(plan_path, snap)
        html = lf_root / LF_REL / "animations" / "animation-01-basis-vectors.html"
        html.write_text("<html><body>CHANGED</body></html>", encoding="utf-8")
        snap2 = build_content_plan_snapshot(
            plan=build_sync_plan(project_root=site, lesson=PILOT_ID),
            state=load_sync_state(state_path),
            config=cfg,
            project_root=site,
            scope={"lesson": PILOT_ID},
        )
        with self.assertRaises(PlanApprovalError):
            verify_approved_plan(plan_path, snap2)

    def test_html_only_change_plans_update_without_markdown_change(self) -> None:
        tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        site, lf_root, state_path, entry = _isolated_pilot_site(tmp)
        cfg = get_source_config()
        src_md = entry.source_markdown_path(cfg)
        pub_mdx = site / "src/content/docs" / entry.raw["destination_mdx"]
        h_md = _sha256_file(src_md)
        h_pub = _sha256_file(pub_mdx)
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=h_md,
                        published_mdx_sha256=h_pub,
                        prepared_body_sha256=h_md,
                        sync_status="published",
                        asset_destinations={},
                        asset_source_hashes={
                            "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations/animations/animation-01-basis-vectors.html": "x",
                        },
                    )
                }
            ),
            state_path,
        )
        html = lf_root / LF_REL / "animations" / "animation-01-basis-vectors.html"
        html.write_text("<html><body>LINE Change</body></html>", encoding="utf-8")
        plan = build_sync_plan(project_root=site, lesson=PILOT_ID)
        updates = [o for o in plan.operations if o.op_type == SyncOpType.UPDATE]
        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0].reason, "assets changed")
        self.assertEqual(updates[0].source_sha256, h_md)

    def test_markdown_only_skips_html_writes(self) -> None:
        tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        site, _, state_path, entry = _isolated_pilot_site(tmp)
        cfg = get_source_config()
        src_md = entry.source_markdown_path(cfg)
        pub_mdx = site / "src/content/docs" / entry.raw["destination_mdx"]
        prior_src = _sha256_file(src_md)
        assets_rel = entry.raw["destination_assets"]
        anim = site / "public" / assets_rel / "animations" / "animation-01-basis-vectors.html"
        before = anim.read_bytes()
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=prior_src,
                        published_mdx_sha256=_sha256_file(pub_mdx),
                        sync_status="published",
                    )
                }
            ),
            state_path,
        )
        src_md.write_text(src_md.read_text(encoding="utf-8") + "\n\n## Recap\n", encoding="utf-8")
        plan = build_sync_plan(project_root=site, lesson=PILOT_ID)
        plan_path = Path(tmp) / "plan.json"
        snap = build_content_plan_snapshot(
            plan=plan,
            state=load_sync_state(state_path),
            config=cfg,
            project_root=site,
            scope={"lesson": PILOT_ID},
        )
        save_approved_plan(plan_path, snap)
        approved = load_approved_plan(plan_path)
        verify_approved_plan(plan_path, snap)
        res = apply_sync_plan(
            plan,
            project_root=site,
            apply=True,
            state_path=state_path,
            registry_path=Path(tmp) / "reg.json",
        )
        self.assertEqual(anim.read_bytes(), before)
        self.assertGreaterEqual(res.files_written, 1)
        self.assertGreaterEqual(len(load_sync_state(state_path).lessons[PILOT_ID].asset_destinations), 2)

    def test_destination_html_manual_edit_conflicts_when_source_unchanged(self) -> None:
        tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        site, lf_root, state_path, entry = _isolated_pilot_site(tmp)
        cfg = get_source_config()
        src_md = entry.source_markdown_path(cfg)
        pub_mdx = site / "src/content/docs" / entry.raw["destination_mdx"]
        h_md = _sha256_file(src_md)
        h_pub = _sha256_file(pub_mdx)
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=h_md,
                        published_mdx_sha256=h_pub,
                        sync_status="published",
                    )
                }
            ),
            state_path,
        )
        plan0 = build_sync_plan(project_root=site, lesson=PILOT_ID)
        html_rel = next(
            e.destination
            for e in plan0.asset_manifest.entries
            if e.destination.endswith("animation-01-basis-vectors.html")
        )
        html_src = lf_root / LF_REL / "animations" / "animation-01-basis-vectors.html"
        src_asset_hash = _sha256_file(html_src)
        dest_html = site / "public" / html_rel
        dest_html.write_text(dest_html.read_text(encoding="utf-8") + "\n<!-- manual -->\n", encoding="utf-8")
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=h_md,
                        published_mdx_sha256=h_pub,
                        sync_status="published",
                        asset_destinations={html_rel: "placeholder"},
                        asset_source_hashes={html_rel: src_asset_hash},
                    )
                }
            ),
            state_path,
        )
        plan = build_sync_plan(project_root=site, lesson=PILOT_ID)
        conflicts = [o for o in plan.operations if o.op_type == SyncOpType.CONFLICT]
        self.assertTrue(conflicts)

    def test_identical_assets_initialize_fingerprints_only(self) -> None:
        tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        self.addCleanup(lambda: os.environ.pop(ENV_SOURCE_ROOT, None))
        self.addCleanup(lambda: os.environ.pop(ENV_SYNC_STATE_PATH, None))
        site, _, state_path, entry = _isolated_pilot_site(tmp)
        cfg = get_source_config()
        src_md = entry.source_markdown_path(cfg)
        pub_mdx = site / "src/content/docs" / entry.raw["destination_mdx"]
        prior_src = _sha256_file(src_md)
        save_sync_state(
            SyncState(
                lessons={
                    PILOT_ID: LessonSyncRecord(
                        lesson_id=PILOT_ID,
                        classification="source_managed",
                        destination_mdx=entry.raw["destination_mdx"],
                        source_sha256=prior_src,
                        published_mdx_sha256=_sha256_file(pub_mdx),
                        sync_status="published",
                        asset_destinations={},
                    )
                }
            ),
            state_path,
        )
        src_md.write_text(src_md.read_text(encoding="utf-8") + "\n\n## Recap only\n", encoding="utf-8")
        plan = build_sync_plan(project_root=site, lesson=PILOT_ID)
        html_entries = [
            e
            for e in plan.asset_manifest.entries
            if PILOT_ID in e.associated_lesson_ids and e.asset_type == AssetType.HTML
        ]
        self.assertTrue(all(e.comparison_status == AssetComparisonStatus.IDENTICAL for e in html_entries))
        apply_sync_plan(
            plan,
            project_root=site,
            apply=True,
            state_path=state_path,
            registry_path=Path(tmp) / "reg.json",
        )
        rec = load_sync_state(state_path).lessons[PILOT_ID]
        self.assertGreaterEqual(len(rec.asset_destinations), 2)
        self.assertGreaterEqual(len(rec.asset_source_hashes), 2)


if __name__ == "__main__":
    unittest.main()