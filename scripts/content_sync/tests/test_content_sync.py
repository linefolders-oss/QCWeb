"""Unit tests for content_sync configuration and resolvers."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import (  # noqa: E402
    DEFAULT_SOURCE_ROOT,
    ENV_SOURCE_ROOT,
    ContentArea,
    SourceNotAvailableError,
    get_source_config,
)
from content_sync.source_resolver import (  # noqa: E402
    MarkdownRole,
    classify_markdown,
    resolve_chapter,
    resolve_module,
    scan_lesson_markdown,
    scan_modules,
)


def _fixture_root() -> Path:
    return Path(tempfile.mkdtemp(prefix="qm-content-sync-"))


def _build_minimal_source(root: Path) -> None:
    """Synthetic Linefolders layout."""
    (root / "BasicMaths" / "Essence of linear algebra" / "01-Vectors" / "notes").mkdir(
        parents=True
    )
    (root / "BasicMaths" / "Essence of linear algebra" / "02-Span").mkdir(parents=True)
    (root / "BasicMaths" / "Summation").mkdir(parents=True)
    (root / "BasicMaths" / "Products").mkdir(parents=True)
    (root / "ClassNotes" / "01 PreCourseVideos&Notes").mkdir(parents=True)
    (root / "ClassNotes" / "09 Quantum Search + Estimation").mkdir(parents=True)
    (root / "ClassNotes" / "10 Future Module").mkdir(parents=True)
    (root / "MyNotes").mkdir(parents=True)
    (root / "embed").mkdir(parents=True)


class TestSourceConfiguration(unittest.TestCase):
    def test_default_source_configuration(self) -> None:
        old = os.environ.pop(ENV_SOURCE_ROOT, None)
        try:
            config = get_source_config()
            self.assertEqual(config.source.root, DEFAULT_SOURCE_ROOT.resolve())
        finally:
            if old is not None:
                os.environ[ENV_SOURCE_ROOT] = old

    def test_environment_variable_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            custom = Path(tmp) / "My Linefolders Root"
            custom.mkdir()
            old = os.environ.get(ENV_SOURCE_ROOT)
            try:
                os.environ[ENV_SOURCE_ROOT] = str(custom)
                config = get_source_config()
                self.assertEqual(config.source.root, custom.resolve())
            finally:
                if old is None:
                    os.environ.pop(ENV_SOURCE_ROOT, None)
                else:
                    os.environ[ENV_SOURCE_ROOT] = old

    def test_explicit_source_root_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            explicit = Path(tmp) / "explicit-root"
            explicit.mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(Path(tmp) / "ignored")
            try:
                config = get_source_config(explicit)
                self.assertEqual(config.source.root, explicit.resolve())
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_configuration_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_root = Path(tmp) / "from-env"
            explicit = Path(tmp) / "from-arg"
            env_root.mkdir()
            explicit.mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(env_root)
            try:
                config = get_source_config(explicit)
                self.assertEqual(config.source.root, explicit.resolve())
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)

    def test_missing_source_directory_does_not_break_import(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "no-such-source"
            config = get_source_config(missing)
            self.assertFalse(config.source.exists())

    def test_require_source_raises_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = get_source_config(Path(tmp) / "missing")
            with self.assertRaises(SourceNotAvailableError):
                config.require_source_root()

    def test_relative_source_root_resolves_against_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rel_child = Path(tmp) / "rel-source"
            rel_child.mkdir()
            old_cwd = Path.cwd()
            try:
                os.chdir(tmp)
                config = get_source_config("rel-source")
                self.assertEqual(config.source.root, rel_child.resolve())
            finally:
                os.chdir(old_cwd)

    def test_paths_with_spaces(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spaced = Path(tmp) / "QuantumMechanics Linefolders" / "Quantum Mechanics"
            spaced.mkdir(parents=True)
            config = get_source_config(spaced)
            ap = config.area_path(ContentArea.CLASS_NOTES)
            self.assertEqual(ap.absolute, spaced / "ClassNotes")

    def test_forward_slash_env_on_windows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            custom = Path(tmp) / "forward"
            custom.mkdir()
            old = os.environ.get(ENV_SOURCE_ROOT)
            try:
                os.environ[ENV_SOURCE_ROOT] = custom.as_posix()
                config = get_source_config()
                self.assertEqual(config.source.root, custom.resolve())
            finally:
                if old is None:
                    os.environ.pop(ENV_SOURCE_ROOT, None)
                else:
                    os.environ[ENV_SOURCE_ROOT] = old


class TestSourceAreas(unittest.TestCase):
    def test_source_area_resolution(self) -> None:
        root = _fixture_root()
        try:
            _build_minimal_source(root)
            config = get_source_config(root)
            for area in ContentArea:
                ap = config.area_path(area)
                self.assertTrue(ap.exists(), ap.missing_message())
        finally:
            _rmtree(root)

    def test_missing_area_diagnostic(self) -> None:
        root = _fixture_root()
        try:
            _build_minimal_source(root)
            (root / "embed").rmdir()
            config = get_source_config(root)
            with self.assertRaises(SourceNotAvailableError) as ctx:
                config.require_area(ContentArea.SHARED_EMBED)
            self.assertIn("embed", str(ctx.exception))
        finally:
            _rmtree(root)


class TestLessonMarkdownResolver(unittest.TestCase):
    def setUp(self) -> None:
        self.lesson = _fixture_root()
        self.lesson.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        _rmtree(self.lesson)

    def test_root_level_notes_md(self) -> None:
        (self.lesson / "notes.md").write_text("# Notes", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        self.assertEqual(scan.primary_resolved, self.lesson / "notes.md")

    def test_nested_notes_notes_md(self) -> None:
        notes = self.lesson / "notes"
        notes.mkdir()
        (notes / "notes.md").write_text("# Notes", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        self.assertEqual(scan.primary_resolved, notes / "notes.md")

    def test_nested_lecture_notes_md(self) -> None:
        notes = self.lesson / "notes"
        notes.mkdir()
        (notes / "lecture-notes.md").write_text("# Lecture", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        self.assertEqual(scan.primary_resolved, notes / "lecture-notes.md")

    def test_standalone_educational_markdown(self) -> None:
        (self.lesson / "03 QC Foundations.md").write_text("# Topic", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        self.assertEqual(scan.primary_resolved, self.lesson / "03 QC Foundations.md")

    def test_ambiguous_primary_candidates(self) -> None:
        notes = self.lesson / "notes"
        notes.mkdir()
        (notes / "notes.md").write_text("a", encoding="utf-8")
        (notes / "lecture-notes.md").write_text("b", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        self.assertTrue(scan.ambiguous_primary)
        self.assertIsNone(scan.primary_resolved)
        self.assertEqual(len(scan.primary_candidates), 2)

    def test_readme_excluded_from_primary(self) -> None:
        (self.lesson / "README.md").write_text("# Readme", encoding="utf-8")
        (self.lesson / "notes.md").write_text("# Notes", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        self.assertEqual(scan.primary_resolved, self.lesson / "notes.md")
        self.assertIn(MarkdownRole.README, scan.by_role)

    def test_practice_and_solutions(self) -> None:
        practice = self.lesson / "practice"
        practice.mkdir()
        (practice / "practice_questions.md").write_text("q", encoding="utf-8")
        (practice / "solutions.md").write_text("s", encoding="utf-8")
        scan = scan_lesson_markdown(self.lesson)
        practice = scan.by_role.get(MarkdownRole.PRACTICE, [])
        self.assertEqual(practice[0].path.name, "practice_questions.md")
        sol = scan.by_role.get(MarkdownRole.SOLUTIONS, [])
        self.assertEqual(sol[0].path.name, "solutions.md")

    def test_transcript_excluded(self) -> None:
        path = self.lesson / "01 Foo Corrected Transcription.md"
        path.write_text("t", encoding="utf-8")
        role = classify_markdown(path, self.lesson).role
        self.assertEqual(role, MarkdownRole.SOURCE_TRANSCRIPT)


class TestModuleAndChapterResolver(unittest.TestCase):
    def test_module_resolution_existing_and_future(self) -> None:
        root = _fixture_root()
        try:
            _build_minimal_source(root)
            config = get_source_config(root)
            m1 = resolve_module(1, config)
            self.assertFalse(m1.ambiguous)
            self.assertEqual(m1.directory.name, "01 PreCourseVideos&Notes")
            m9 = resolve_module(9, config)
            self.assertTrue(m9.is_empty)
            m10 = resolve_module(10, config)
            self.assertEqual(m10.directory.name, "10 Future Module")
        finally:
            _rmtree(root)

    def test_duplicate_module_numbers(self) -> None:
        root = _fixture_root()
        try:
            cn = root / "ClassNotes"
            cn.mkdir(parents=True)
            (cn / "05 Core Algorithms").mkdir()
            (cn / "05 Another Core").mkdir()
            config = get_source_config(root)
            res = resolve_module(5, config)
            self.assertTrue(res.ambiguous)
            self.assertIsNone(res.directory)
            self.assertEqual(len(res.directories), 2)
        finally:
            _rmtree(root)

    def test_missing_module(self) -> None:
        root = _fixture_root()
        try:
            _build_minimal_source(root)
            config = get_source_config(root)
            res = resolve_module(99, config)
            self.assertEqual(res.directories, ())
        finally:
            _rmtree(root)

    def test_chapter_resolution_and_future(self) -> None:
        root = _fixture_root()
        try:
            ela = root / "BasicMaths" / "Essence of linear algebra"
            (ela / "01-Vectors").mkdir(parents=True)
            (ela / "17-New Topic").mkdir(parents=True)
            config = get_source_config(root)
            c1 = resolve_chapter(1, config)
            self.assertEqual(c1.directory.name, "01-Vectors")
            c17 = resolve_chapter(17, config)
            self.assertEqual(c17.directory.name, "17-New Topic")
            c99 = resolve_chapter(99, config)
            self.assertEqual(c99.directories, ())
        finally:
            _rmtree(root)

    def test_duplicate_chapter_numbers(self) -> None:
        root = _fixture_root()
        try:
            ela = root / "BasicMaths" / "Essence of linear algebra"
            ela.mkdir(parents=True)
            (ela / "03-Alpha").mkdir()
            (ela / "03-Beta").mkdir()
            config = get_source_config(root)
            res = resolve_chapter(3, config)
            self.assertTrue(res.ambiguous)
        finally:
            _rmtree(root)

    def test_scan_modules_dynamic(self) -> None:
        root = _fixture_root()
        try:
            _build_minimal_source(root)
            scan = scan_modules(get_source_config(root))
            self.assertIn(9, scan.by_number)
            self.assertIn(10, scan.by_number)
        finally:
            _rmtree(root)


class TestDiagnosticScript(unittest.TestCase):
    def test_read_only_diagnostic_exit_codes(self) -> None:
        script = _SCRIPTS / "check-content-source.py"
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing-root"
            proc = subprocess.run(
                [sys.executable, str(script), "--source-root", str(missing)],
                capture_output=True,
                text=True,
                cwd=_SCRIPTS.parent,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("MISSING", proc.stdout)


def _rmtree(path: Path) -> None:
    import shutil

    if path.exists():
        shutil.rmtree(path, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()