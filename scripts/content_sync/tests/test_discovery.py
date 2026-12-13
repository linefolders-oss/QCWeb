"""Phase 4 content discovery tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.discovery import run_discovery
from content_sync.discovery_manifest import DiscoveryEntryStatus, ModulePublicationStatus
from content_sync.mapping import load_content_map
from content_sync.slug_utils import collision_keys, module_slug, slugify_segment
from content_sync.write_guard import require_migration_write_permission, MigrationWriteBlockedError


def _tree(root: Path) -> None:
    """Minimal Linefolders-like layout."""
    (root / "ClassNotes" / "09 Quantum Search + Estimation").mkdir(parents=True)
    (root / "ClassNotes" / "09 Quantum Search + Estimation" / "01 part a.txt").write_text("transcript", encoding="utf-8")
    m10 = root / "ClassNotes" / "10 Future Module"
    m10.mkdir(parents=True)
    les = m10 / "01 Grovers Algorithm"
    les.mkdir()
    (les / "notes").mkdir()
    (les / "notes" / "lecture-notes.md").write_text("# Grover\n\n$$\n|0\\rangle\n$$\n", encoding="utf-8")
    ela = root / "BasicMaths" / "Essence of linear algebra" / "17-New Mathematics Topic"
    ela.mkdir(parents=True)
    (ela / "notes").mkdir()
    (ela / "notes" / "lecture-notes.md").write_text("# Ch17", encoding="utf-8")
    (root / "BasicMaths" / "Summation").mkdir(parents=True)
    (root / "embed").mkdir()
    (root / "MyNotes").mkdir()


class TestDiscovery(unittest.TestCase):
    def test_module_09_source_material_only_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _tree(root)
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config())
                m9 = next(m for m in manifest.modules if m.module_number == 9)
                self.assertEqual(m9.status, ModulePublicationStatus.SOURCE_MATERIAL_ONLY)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_module_10_discovered_with_lesson(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _tree(root)
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config(), new_only=False)
                new = [e for e in manifest.entries if e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE]
                self.assertGreaterEqual(len(new), 1)
                self.assertTrue(any("10 Future" in e.source_lesson_directory for e in new))
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_future_chapter_17_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _tree(root)
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config(), chapter_filter=17, new_only=True)
                self.assertEqual(len(manifest.entries), 1)
                self.assertIn("17-new-mathematics-topic", manifest.entries[0].slug)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_existing_map_preserved(self) -> None:
        cm = load_content_map()
        self.assertEqual(len(cm.entries), 64)
        with tempfile.TemporaryDirectory() as tmp:
            os.environ[ENV_SOURCE_ROOT] = tmp
            try:
                manifest = run_discovery(get_source_config(), new_only=False)
                slugs = {e.slug for e in manifest.entries if e.slug}
                self.assertIn("basic-mathematics/essence-linear-algebra/01-vectors", slugs)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_website_primary_status_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ[ENV_SOURCE_ROOT] = tmp
            try:
                manifest = run_discovery(get_source_config())
                wp = [e for e in manifest.entries if e.discovery_status == DiscoveryEntryStatus.WEBSITE_PRIMARY]
                self.assertEqual(len(wp), 3)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_slugify_deterministic(self) -> None:
        a = module_slug(9, "09 Quantum Search + Estimation")
        b = module_slug(9, "09 Quantum Search + Estimation")
        self.assertEqual(a, b)
        self.assertIn("module-09", a)

    def test_slug_collision_keys_case_insensitive(self) -> None:
        keys = collision_keys("A/B", "a/b.mdx")
        self.assertEqual(len(keys), len(set(k.lower() for k in keys)))

    def test_duplicate_module_detection_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cn = root / "ClassNotes"
            (cn / "05 Core Algorithms").mkdir(parents=True)
            (cn / "05 Another Core").mkdir(parents=True)
            (root / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config())
                self.assertGreaterEqual(manifest.summary.ambiguous_modules, 1)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_empty_markdown_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cn = root / "ClassNotes" / "11 Empty Lesson"
            (cn / "notes").mkdir(parents=True)
            (cn / "notes" / "notes.md").write_text("", encoding="utf-8")
            (root / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config(), module_filter=11)
                new = [e for e in manifest.entries if e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE]
                self.assertEqual(len(new), 0)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_transcript_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ClassNotes" / "03 QC Foundations").mkdir(parents=True)
            (root / "ClassNotes" / "03 QC Foundations" / "QC Part A Transcription.md").write_text("t", encoding="utf-8")
            (root / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config(), module_filter=3)
                self.assertGreaterEqual(manifest.summary.excluded_markdown_files, 1)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_json_output_machine_readable(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(_SCRIPTS / "discover-content.py"), "--json"],
            capture_output=True,
            text=True,
            cwd=_ROOT,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        self.assertIn("summary", data)
        self.assertIn("entries", data)

    def test_discovery_does_not_modify_website(self) -> None:
        docs = _ROOT / "src" / "content" / "docs"
        before = {p: p.stat().st_mtime_ns for p in docs.rglob("*.mdx")}
        subprocess.run(
            [sys.executable, str(_SCRIPTS / "discover-content.py")],
            cwd=_ROOT,
            check=False,
        )
        after = {p: p.stat().st_mtime_ns for p in docs.rglob("*.mdx")}
        self.assertEqual(before, after)

    def test_write_guard_still_enabled(self) -> None:
        with self.assertRaises(MigrationWriteBlockedError):
            require_migration_write_permission(force=True)

    def test_nested_lecture_notes_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            les = root / "ClassNotes" / "12 Module" / "Lesson A"
            (les / "notes").mkdir(parents=True)
            (les / "notes" / "lecture-notes.md").write_text("# L", encoding="utf-8")
            (root / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(root)
            try:
                manifest = run_discovery(get_source_config(), module_filter=12, new_only=True)
                self.assertEqual(len(manifest.entries), 1)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_slugify_unicode_stripped(self) -> None:
        self.assertEqual(slugify_segment("Grover's Algorithm"), "grover-s-algorithm")


if __name__ == "__main__":
    unittest.main()