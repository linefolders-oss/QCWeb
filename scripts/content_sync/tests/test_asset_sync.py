"""Phase 5 asset synchronization tests."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import patch_html_embed_script, prepare_html_content
from content_sync.asset_discovery import (
    discover_lesson_asset_files,
    map_source_asset_to_destination,
    windows_collision_key,
)
from content_sync.asset_manifest import AssetComparisonStatus
from content_sync.asset_sync import build_asset_manifest, execute_manifest_to_staging, verify_html_embed_protocol
from content_sync.asset_validation import validate_generated_mdx
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.discovery_config import ASSET_DIRECTORY_NAMES
from content_sync.html_dependencies import collect_local_dependencies, is_external_reference
from content_sync.mapping import ContentMapEntry
from content_sync.qm_converter import rewrite_images
from content_sync.staging import assert_safe_staging_root
from content_sync.write_guard import MigrationWriteBlockedError, require_migration_write_permission


class TestAssetSync(unittest.TestCase):
    def test_html_patch_idempotent_and_injects_child(self) -> None:
        html = "<html><body><p>Hi</p></body></html>"
        once = prepare_html_content(html)
        twice = prepare_html_content(once)
        self.assertEqual(once, twice)
        self.assertIn("/embed/qm-embed-child.js", once)

    def test_no_duplicate_embed_on_second_patch(self) -> None:
        html = '<script src="/embed/qm-embed-child.js" defer></script><body></body>'
        self.assertEqual(prepare_html_content(html), html)

    def test_rewrite_images_avoids_double_assets_path(self) -> None:
        root = "/quantum-mechanics/module-04-qc-foundations-continued/assets"
        out = rewrite_images("](assets/foo.png)", "/x/images", root)
        self.assertIn("/module-04-qc-foundations-continued/assets/foo.png", out)
        self.assertNotIn("/assets/assets/", out)

    def test_map_module_shared_assets_destination(self) -> None:
        lesson = Path("/tmp/lesson")
        f = lesson / "assets" / "quiz.html"
        dest = map_source_asset_to_destination(
            f,
            lesson,
            "quantum-mechanics/module-04-qc-foundations-continued/assets",
        )
        self.assertEqual(
            dest,
            "quantum-mechanics/module-04-qc-foundations-continued/assets/quiz.html",
        )

    def test_map_supplementary_assets_images_flatten(self) -> None:
        lesson = Path("/tmp/MyNotes/MarkdownNotes")
        f = lesson / "assets" / "images" / "circuit.png"
        dest = map_source_asset_to_destination(
            f,
            lesson,
            "quantum-mechanics/supplementary/images",
        )
        self.assertEqual(dest, "quantum-mechanics/supplementary/images/circuit.png")

    def test_discover_html_and_images_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            les = root / "ClassNotes" / "10 Future" / "01 Lesson"
            (les / "animations").mkdir(parents=True)
            (les / "images").mkdir(parents=True)
            (les / "animations" / "demo.html").write_text("<html><body></body></html>", encoding="utf-8")
            (les / "images" / "pic.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (root / "BasicMaths").mkdir()
            (root / "MyNotes").mkdir()
            (root / "embed").mkdir()
            entry = ContentMapEntry(
                raw={
                    "slug": "quantum-mechanics/module-10-future/lesson",
                    "source_directory": "ClassNotes/10 Future/01 Lesson",
                    "destination_assets": "quantum-mechanics/module-10-future/lesson",
                    "module": 10,
                }
            )
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                cfg = get_source_config()
                files, dirs, _ = discover_lesson_asset_files(entry, cfg)
                self.assertEqual(len(files), 2)
                self.assertTrue(any(p.suffix == ".html" for p in files))
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_excludes_env_and_py(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            les = root / "ClassNotes" / "10 Future" / "01 Lesson" / "assets"
            les.mkdir(parents=True)
            (les / ".env").write_text("SECRET=1", encoding="utf-8")
            (les / "tool.py").write_text("print(1)", encoding="utf-8")
            (les / "ok.png").write_bytes(b"png")
            (root / "BasicMaths").mkdir()
            (root / "MyNotes").mkdir()
            (root / "embed").mkdir()
            entry = ContentMapEntry(
                raw={
                    "slug": "x/y",
                    "source_directory": "ClassNotes/10 Future/01 Lesson",
                    "destination_assets": "quantum-mechanics/x",
                }
            )
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                files, _, _ = discover_lesson_asset_files(entry, get_source_config())
                names = {p.name for p in files}
                self.assertIn("ok.png", names)
                self.assertNotIn(".env", names)
                self.assertNotIn("tool.py", names)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_staging_rejects_production_public(self) -> None:
        project = Path(__file__).resolve().parents[3]
        with self.assertRaises(MigrationWriteBlockedError):
            assert_safe_staging_root(project / "public", project)

    def test_staging_copy_and_embed_protocol(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src_root = root / "source"
            les = src_root / "ClassNotes" / "10 Future" / "01 Lesson" / "animations"
            les.mkdir(parents=True)
            (les / "demo.html").write_text("<html><body><p>x</p></body></html>", encoding="utf-8")
            (src_root / "BasicMaths").mkdir()
            (src_root / "MyNotes").mkdir()
            (src_root / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(src_root)
            try:
                cfg = get_source_config()
                project = Path(__file__).resolve().parents[3]
                entry = ContentMapEntry(
                    raw={
                        "slug": "quantum-mechanics/module-10-future/lesson",
                        "source_directory": "ClassNotes/10 Future/01 Lesson",
                        "destination_assets": "quantum-mechanics/module-10-future/lesson",
                        "module": 10,
                        "mapping_status": "new_candidate",
                        "role": "lesson",
                        "conversion_profile": "qm_lesson",
                    }
                )
                from content_sync.asset_discovery import build_manifest_entry
                from content_sync.asset_manifest import AssetManifest

                lesson_dir = src_root / "ClassNotes/10 Future/01 Lesson"
                me = build_manifest_entry(
                    lesson_dir / "animations/demo.html", entry, cfg, lesson_dir, project
                )
                manifest = AssetManifest(entries=[me])
                stage = root / "stage"
                n = execute_manifest_to_staging(manifest, stage, cfg, project_root=project)
                self.assertEqual(n, 1)
                staged = stage / "public" / "quantum-mechanics/module-10-future/lesson/animations/demo.html"
                self.assertTrue(staged.is_file())
                self.assertEqual(verify_html_embed_protocol(staged), [])
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_destination_conflict_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "source"
            mdir = src / "ClassNotes" / "04 Module" / "L1" / "images"
            mdir.mkdir(parents=True)
            (mdir / "a.png").write_bytes(b"a")
            mdir2 = src / "ClassNotes" / "04 Module" / "L2" / "images"
            mdir2.mkdir(parents=True)
            (mdir2 / "a.png").write_bytes(b"b")
            (src / "BasicMaths").mkdir()
            (src / "MyNotes").mkdir()
            (src / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(src)
            try:
                cfg = get_source_config()
                # synthetic map not used — build from two entries via manual manifest merge tested elsewhere
                k1 = windows_collision_key("quantum-mechanics/foo/A.PNG")
                k2 = windows_collision_key("quantum-mechanics/foo/a.png")
                self.assertEqual(k1, k2)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_external_cdn_preserved(self) -> None:
        self.assertTrue(is_external_reference("https://cdn.example.com/lib.js"))
        self.assertTrue(is_external_reference("/embed/foo.js"))

    def test_html_dependency_resolution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a.html").write_text('<script src="b.js"></script>', encoding="utf-8")
            (d / "b.js").write_text("export {}", encoding="utf-8")
            deps, warnings = collect_local_dependencies(d / "a.html")
            self.assertEqual(len(deps), 1)
            self.assertEqual(warnings, [])

    def test_lesson_embed_validation_planned(self) -> None:
        from content_sync.asset_manifest import AssetManifest, AssetManifestEntry, AssetPreviewSummary, AssetProcessing, AssetType

        manifest = AssetManifest(
            entries=[
                AssetManifestEntry(
                    source="s/a.html",
                    destination="quantum-mechanics/m/animations/a.html",
                    asset_type=AssetType.HTML,
                    processing=AssetProcessing.PATCH_AND_COPY,
                    owner_lesson_id="quantum-mechanics/m/l",
                )
            ],
            summary=AssetPreviewSummary(),
        )
        body = '<LessonEmbed src="/quantum-mechanics/m/animations/a.html" title="A"/>'
        vals = validate_generated_mdx(
            "quantum-mechanics/m/l",
            body,
            manifest,
            staged_public=None,
            production_public=Path(__file__).resolve().parents[3] / "public",
        )
        self.assertTrue(all(v.valid for v in vals))

    def test_write_guard_still_blocks(self) -> None:
        with self.assertRaises(MigrationWriteBlockedError):
            require_migration_write_permission()