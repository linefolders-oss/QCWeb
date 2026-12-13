"""Phase 3 migration configuration, mapping, and preview tests."""

from __future__ import annotations

import importlib.util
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
from content_sync.mapping import load_content_map, validate_content_map
from content_sync.markdown_converter import apply_essence_math_pipeline
from content_sync.migration_paths import resolve_notes_file, set_migration_source_root
from content_sync.qm_converter import convert_qm_lesson_body
from content_sync.write_guard import MigrationWriteBlockedError, require_migration_write_permission


def _import_script(name: str) -> object:
    path = _SCRIPTS / name
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class TestMigrationPhase3(unittest.TestCase):
    def test_migrate_modules_import_without_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ[ENV_SOURCE_ROOT] = tmp
            try:
                _import_script("migrate-essence-chapter.py")
                _import_script("migrate-qm-modules-01-03.py")
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_explicit_source_root_on_migrate_essence(self) -> None:
        essence = _import_script("migrate-essence-chapter.py")
        self.assertTrue(hasattr(essence, "essence_root"))

    def test_content_map_has_64_trackable_slugs(self) -> None:
        cm = load_content_map()
        slugs = {e.slug for e in cm.trackable_lesson_entries()}
        self.assertEqual(len(slugs), 64)

    def test_no_duplicate_destination_mdx(self) -> None:
        cm = load_content_map()
        dests = [e.raw["destination_mdx"] for e in cm.entries]
        self.assertEqual(len(dests), len(set(dests)))

    def test_module_09_excluded(self) -> None:
        cm = load_content_map()
        self.assertTrue(any(x.get("module") == 9 for x in cm.excluded_modules))

    def test_essence_lecture_notes_resolution_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lesson = Path(tmp) / "chapter"
            (lesson / "notes").mkdir(parents=True)
            (lesson / "notes" / "lecture-notes.md").write_text("# V", encoding="utf-8")
            p = resolve_notes_file("notes/lecture-notes.md", base=lesson)
            self.assertIsNotNone(p)

    def test_lecture_notes_at_root_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lesson = Path(tmp)
            (lesson / "Lecture_Notes.md").write_text("# L", encoding="utf-8")
            p = resolve_notes_file("Lecture_Notes.md", base=lesson)
            self.assertIsNotNone(p)

    def test_math_pipeline_preserves_display_math(self) -> None:
        src = "Before\n$$\n\\frac{1}{2}\n$$\nAfter"
        out = apply_essence_math_pipeline(src)
        self.assertIn("\\frac{1}{2}", out)

    def test_qm_math_preserves_latex_line_break_spacing(self) -> None:
        src = (
            "$$\n\\begin{aligned}\n"
            "a &= b \\\\[4pt]\n"
            "c &= d\n"
            "\\end{aligned}\n$$"
        )
        from content_sync.qm_converter import apply_qm_math_pipeline

        out = apply_qm_math_pipeline(src)
        self.assertIn("\\\\[4pt]", out)
        self.assertNotIn("\n$$\n4pt]", out)

    def test_qm_math_keeps_latex_braces_verbatim(self) -> None:
        from content_sync.qm_converter import apply_qm_math_pipeline

        src = "$$\n\\text{Number of states}=2^n\n\\begin{bmatrix}1\\end{bmatrix}\n$$ and $\\{0,1\\}^n$"
        out = apply_qm_math_pipeline(src)
        self.assertIn("\\text{Number of states}", out)
        self.assertIn("\\begin{bmatrix}", out)
        self.assertIn("$\\{0,1\\}^n$", out)
        self.assertNotIn("{{", out)
        self.assertNotIn("\\lbrace", out)

    def test_display_math_matrix_collapses_doubled_row_separators(self) -> None:
        from content_sync.matrix_row_separators import fix_matrix_doubled_row_separators_in_display_math

        src = "$$\n|\\psi\\rangle=\\begin{bmatrix}\\alpha\\\\\\\\\\beta\\end{bmatrix}\n$$"
        out, n = fix_matrix_doubled_row_separators_in_display_math(src)
        self.assertGreater(n, 0)
        self.assertIn("\\alpha\\\\beta", out)
        self.assertNotIn("\\\\\\\\", out)

    def test_qm_bra_ket_inline(self) -> None:
        body, _ = convert_qm_lesson_body(
            "State $|\\psi\\rangle$ and $\\alpha$",
            public_url_root="/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a",
        )
        self.assertIn("|\\psi\\rangle", body)

    def test_iframe_to_lesson_embed(self) -> None:
        md = (
            '<iframe data-qm-embed src="../animations/demo.html" '
            'title="Demo"></iframe>'
        )
        body, count = convert_qm_lesson_body(
            md,
            public_url_root="/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a",
        )
        self.assertGreater(count, 0)
        self.assertIn("LessonEmbed", body)

    def test_image_path_rewrite(self) -> None:
        body, _ = convert_qm_lesson_body(
            "![](../images/foo.png)",
            public_url_root="/quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a",
        )
        self.assertIn("/images/foo.png", body)
        self.assertNotIn("(../images/", body)

    def test_write_guard_blocks_production(self) -> None:
        with self.assertRaises(MigrationWriteBlockedError):
            require_migration_write_permission(force=True)

    def test_preview_subprocess_read_only(self) -> None:
        docs = _ROOT / "src" / "content" / "docs"
        before = {p: p.stat().st_mtime_ns for p in docs.rglob("*.mdx")}
        proc = subprocess.run(
            [sys.executable, str(_SCRIPTS / "preview-content-migration.py"), "--chapter", "1"],
            capture_output=True,
            text=True,
            cwd=_ROOT,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        after = {p: p.stat().st_mtime_ns for p in docs.rglob("*.mdx")}
        self.assertEqual(before, after)

    def test_no_obsidian_paths_in_migrate_essence_source(self) -> None:
        text = (_SCRIPTS / "migrate-essence-chapter.py").read_text(encoding="utf-8")
        self.assertNotIn("MyLearningNotes", text)
        self.assertNotIn("Obsidian", text)

    def test_mapping_json_loads(self) -> None:
        data = json.loads(
            (_SCRIPTS / "content_sync" / "existing_content_map.json").read_text(encoding="utf-8")
        )
        self.assertEqual(data["version"], 1)
        self.assertEqual(len(data["entries"]), 64)

    def test_validate_map_detects_missing_source_in_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            set_migration_source_root(tmp)
            cfg = get_source_config(tmp)
            cm = load_content_map()
            cm = validate_content_map(cm, cfg, project_root=_ROOT)
            missing = [i for i in cm.issues if "Source markdown missing" in i]
            self.assertGreater(len(missing), 0)

    def test_build_01_vectors_deprecated(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(_SCRIPTS / "build-01-vectors-mdx.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()